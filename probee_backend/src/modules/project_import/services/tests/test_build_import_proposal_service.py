from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from src.modules.project_import.services.build_import_proposal_service import SHEET_SUMMARY_KEY, BuildImportProposalService
from src.modules.project_import.services.tests.test_extract_project_sheet_service import FakeLlm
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
