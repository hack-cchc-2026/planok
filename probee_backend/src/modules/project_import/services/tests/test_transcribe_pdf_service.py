from pathlib import Path

import pytest

from src.core.clients.llm_client import LlmUnavailableError
from src.modules.project_import.services.transcribe_pdf_service import TranscribePdfService
from src.shared.helpers.imports.pdf_transcription_prompt_helper import KIND_BUDGET, KIND_GANTT
from src.shared.helpers.imports.tests.pdf_support import FakeTranscriber, budget_pdf, build_text_pdf, gantt_pdf

FIXTURES = Path(__file__).resolve().parents[5] / "test" / "fixtures" / "imports"
BUDGET = budget_pdf((FIXTURES / "presupuesto_mirador_reducido.xlsx").read_bytes(), rows_per_page=4)
GANTT = gantt_pdf((FIXTURES / "gantt_mirador_reducida.xlsx").read_bytes(), rows_per_page=4)


class DownLlm:
    def __init__(self):
        self.calls = 0

    async def converse(self, system, messages, tools, max_tokens):
        self.calls += 1
        raise LlmUnavailableError("El servicio no responde")


@pytest.mark.unit
class TestTranscribePdfService:
    async def test_reads_every_page_in_batches_and_counts_the_tokens(self):
        llm = FakeTranscriber(BUDGET)
        service = TranscribePdfService(llm)

        transcription, warning = await service.execute(BUDGET.data, KIND_BUDGET)

        assert warning is None
        assert llm.calls[0] == [1, 2, 3]
        assert transcription.pages_read == list(range(1, len(BUDGET.replies) + 1))
        assert len(transcription.budget_rows) == sum(len(reply["rows"]) for reply in BUDGET.replies.values())
        assert (transcription.parameters.uf_value, transcription.warnings) == (41000, [])
        assert service.usage == {"calls": len(llm.calls), "inputTokens": 1000 * len(llm.calls), "outputTokens": 400 * len(llm.calls)}

    async def test_a_batch_that_fails_twice_is_left_out_with_a_warning(self):
        llm = FakeTranscriber(GANTT, broken_pages={2})
        service = TranscribePdfService(llm)

        transcription, warning = await service.execute(GANTT.data, KIND_GANTT)

        assert warning is None
        assert llm.calls[:2] == [[1, 2, 3], [1, 2, 3]]
        assert 1 not in transcription.pages_read and 4 in transcription.pages_read
        assert transcription.warnings == ["No pude leer las páginas 1 a 3 de la Gantt: revisa que no falten filas."]
        assert transcription.cutoff_date is not None

    async def test_nothing_read_means_no_transcription_and_asks_for_the_excel(self):
        llm = DownLlm()

        transcription, warning = await TranscribePdfService(llm).execute(BUDGET.data, KIND_BUDGET)

        assert transcription is None
        assert warning == "No pude leer el presupuesto en PDF con el asistente (El servicio no responde). Sube el presupuesto en Excel o vuelve a intentarlo."
        assert llm.calls == 2 * len(range(0, len(BUDGET.replies), 3))

    async def test_long_pdfs_and_scanned_pages_get_warnings(self, monkeypatch):
        monkeypatch.setattr("src.modules.project_import.services.transcribe_pdf_service.MAX_PDF_IMPORT_PAGES", 2)
        pages = [["Una página con texto suficiente para leerla"], ["x"], ["Otra página con texto suficiente para leerla"]]

        transcription, _ = await TranscribePdfService(FakeTranscriber(GANTT)).execute(build_text_pdf(pages), KIND_GANTT)

        assert transcription.warnings == [
            "La Gantt en PDF tiene 3 páginas: se leyeron solo las primeras 2. Si faltan filas, sube la Gantt en Excel.",
            "La página 2 de la Gantt no trae texto y se leyó como imagen: revisa sus números con más cuidado.",
        ]

    async def test_a_file_that_is_not_a_pdf_is_not_read(self):
        transcription, warning = await TranscribePdfService(FakeTranscriber(GANTT)).execute(b"hola", KIND_GANTT)

        assert (transcription, warning) == (None, "No pude abrir la Gantt en PDF. Sube la Gantt en Excel.")
