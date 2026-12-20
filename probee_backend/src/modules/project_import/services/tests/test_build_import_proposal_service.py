from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from src.modules.project_import.services.build_import_proposal_service import SHEET_SUMMARY_KEY, BuildImportProposalService
from src.modules.project_import.services.tests.test_extract_project_sheet_service import FakeLlm
from src.shared.helpers.imports.cached_transcription_helper import PDF_TRANSCRIPTION_KEY
from src.shared.helpers.imports.tests.pdf_support import FakeTranscriber, budget_pdf, gantt_pdf
from src.shared.helpers.imports.tests.workbook_support import build_budget_workbook, build_gantt_workbook

FILES = {
    "budget": build_budget_workbook(),
    "gantt": build_gantt_workbook(),
    "sheet": b"%PDF-1.7 ficha",
}


def stored(key: str, kind: str, filename: str, summary: dict | None = None):
    return SimpleNamespace(id=f"f-{key}", storage_key=key, kind=kind, filename=filename, summary=summary or {})


def build_service(llm=None, sheet_summary=None):
    documents = [
        (SimpleNamespace(doc_type="ficha"), stored("sheet", "pdf", "ficha.pdf", sheet_summary)),
        (SimpleNamespace(doc_type="presupuesto"), stored("budget", "xlsx", "presupuesto.xlsx")),
        (SimpleNamespace(doc_type="gantt"), stored("gantt", "xlsx", "gantt.xlsx")),
    ]
    find_project = AsyncMock()
    find_project.execute.return_value = SimpleNamespace(id="p1", name="Mirador (borrador)")
    list_documents = AsyncMock()
    list_documents.execute.return_value = documents
    save_file = AsyncMock()
    storage = AsyncMock()
    storage.load.side_effect = lambda key: FILES[key]
    service = BuildImportProposalService(find_project, list_documents, save_file, storage, lambda: llm)
    return service, save_file


@pytest.mark.unit
class TestBuildImportProposalService:
    async def test_reads_the_data_sheet_with_the_model_and_keeps_it_for_next_time(self):
        llm = FakeLlm('{"name": "Edificio Mirador Los Aromos", "contractorName": "Constructora Mirador"}')
        service, save_file = build_service(llm)

        proposal = await service.execute("t1", "p1")

        assert (proposal.project.name, proposal.project.contractor_name) == ("Edificio Mirador Los Aromos", "Constructora Mirador")
        assert proposal.sources["contractorName"] == "ficha.pdf"
        saved = save_file.execute.await_args.args[0]
        assert saved.summary[SHEET_SUMMARY_KEY]["contractorName"] == "Constructora Mirador"

    async def test_uses_the_data_sheet_already_read(self):
        llm = FakeLlm("{}")
        service, _ = build_service(llm, {SHEET_SUMMARY_KEY: {"name": "Guardado"}})

        proposal = await service.execute("t1", "p1")

        assert proposal.project.name == "Guardado"
        assert llm.calls == []

    async def test_without_an_assistant_skips_the_data_sheet_with_a_warning(self):
        service, _ = build_service(None)

        proposal = await service.execute("t1", "p1")

        assert proposal.project.name == "Mirador (borrador)"
        assert any(warning.origin == "ficha" and "deshabilitado" in warning.message for warning in proposal.warnings)
        assert proposal.weight_sum_bp == 10_000


PDF_FIXTURES = Path(__file__).resolve().parents[5] / "test" / "fixtures" / "imports"
BUDGET_PDF = budget_pdf((PDF_FIXTURES / "presupuesto_mirador_reducido.xlsx").read_bytes())
GANTT_PDF = gantt_pdf((PDF_FIXTURES / "gantt_mirador_reducida.xlsx").read_bytes())


def build_pdf_service(llm, budget_summary=None, recorder=None):
    files = {"budget": BUDGET_PDF.data, "gantt": GANTT_PDF.data}
    documents = [
        (SimpleNamespace(doc_type="presupuesto"), stored("budget", "pdf", "01_Presupuesto.pdf", budget_summary)),
        (SimpleNamespace(doc_type="gantt"), stored("gantt", "pdf", "02_Carta_Gantt.pdf")),
    ]
    find_project = AsyncMock()
    find_project.execute.return_value = SimpleNamespace(id="p1", name="Mirador (borrador)")
    list_documents = AsyncMock()
    list_documents.execute.return_value = documents
    save_file = AsyncMock()
    storage = AsyncMock()
    storage.load.side_effect = lambda key: files[key]
    return BuildImportProposalService(find_project, list_documents, save_file, storage, lambda: llm, recorder), save_file


@pytest.mark.unit
class TestPdfBudgetAndGantt:
    async def test_the_model_transcribes_both_pdfs_once_and_the_usage_is_recorded(self):
        llm = FakeTranscriber(BUDGET_PDF, GANTT_PDF)
        recorder = AsyncMock()
        service, save_file = build_pdf_service(llm, recorder=recorder)

        proposal = await service.execute("t1", "p1")

        assert proposal.weight_sum_bp == 10_000
        assert all(item.read_by_model for item in proposal.work_items)
        assert proposal.budget.read_by_model and proposal.budget.chapters[0].page == 1
        assert "cutoffDate" in proposal.model_fields
        kinds = sorted(call.args[0].summary[PDF_TRANSCRIPTION_KEY]["kind"] for call in save_file.execute.await_args_list)
        assert kinds == ["gantt", "presupuesto"]
        assert recorder.await_args.args[0]["calls"] == len(llm.calls)

    async def test_reopening_the_proposal_uses_what_was_already_transcribed(self):
        first, _ = build_pdf_service(FakeTranscriber(BUDGET_PDF, GANTT_PDF))
        await first.execute("t1", "p1")
        cached = first.list_project_documents_repository.execute.return_value[0][1].summary
        llm = FakeTranscriber(BUDGET_PDF, GANTT_PDF)
        service, _ = build_pdf_service(llm, budget_summary=cached)

        proposal = await service.execute("t1", "p1")

        assert set(llm.kinds) == {"gantt"}
        assert proposal.budget.item_count > 0

    async def test_without_an_assistant_it_asks_for_the_excel_and_invents_nothing(self):
        service, save_file = build_pdf_service(None)

        proposal = await service.execute("t1", "p1")

        messages = {(warning.origin, warning.message) for warning in proposal.warnings}
        assert ("presupuesto", "El asistente de la organización no está configurado: el presupuesto en PDF no se leyó. Sube el presupuesto en Excel.") in messages
        assert ("gantt", "El asistente de la organización no está configurado: la Gantt en PDF no se leyó. Sube la Gantt en Excel.") in messages
        assert (proposal.work_items, proposal.budget) == ([], None)
        save_file.execute.assert_not_awaited()
