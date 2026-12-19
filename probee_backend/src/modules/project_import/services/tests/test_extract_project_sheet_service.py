from datetime import date

import pytest

from src.core.clients.llm_client import LlmUnavailableError
from src.modules.project_import.services.extract_project_sheet_service import ExtractProjectSheetService
from src.shared.constants.file_constants import MAX_MODEL_DOCUMENT_BYTES

PDF = b"%PDF-1.7 ficha"


class FakeLlm:
    def __init__(self, reply: str | None = None, error: LlmUnavailableError | None = None):
        self.reply = reply
        self.error = error
        self.calls: list[tuple] = []

    async def converse(self, system, messages, tools, max_tokens):
        self.calls.append((system, messages, tools, max_tokens))
        if self.error:
            raise self.error
        return {"message": {"role": "assistant", "content": [{"text": self.reply}]}, "stopReason": "end_turn", "usage": {}}


@pytest.mark.unit
class TestExtractProjectSheetService:
    async def test_sends_the_pdf_and_validates_the_json(self):
        llm = FakeLlm(
            '{"name": "Edificio Mirador Los Aromos", "ownerName": "Inmobiliaria Los Aromos", '
            '"contractMode": "Suma alzada", "retentionPct": 5, "startDate": "2027-01-04", "endDate": "2028-03-31"}'
        )

        sheet, warning = await ExtractProjectSheetService(llm).execute(PDF)

        assert warning is None
        assert (sheet.name, sheet.owner_name, sheet.retention_pct) == ("Edificio Mirador Los Aromos", "Inmobiliaria Los Aromos", 5)
        assert (sheet.start_date, sheet.end_date) == (date(2027, 1, 4), date(2028, 3, 31))
        document = llm.calls[0][1][0]["content"][0]["document"]
        assert (document["format"], document["source"]["bytes"]) == ("pdf", PDF)
        assert llm.calls[0][2] == []

    async def test_a_reply_without_json_is_a_warning(self):
        sheet, warning = await ExtractProjectSheetService(FakeLlm("No sé")).execute(PDF)

        assert sheet is None
        assert "complétalos a mano" in warning

    async def test_a_model_failure_is_a_warning(self):
        llm = FakeLlm(error=LlmUnavailableError("El modelo no responde", code="timeout"))

        sheet, warning = await ExtractProjectSheetService(llm).execute(PDF)

        assert sheet is None
        assert warning.endswith("El modelo no responde")

    async def test_a_large_pdf_is_not_sent(self):
        llm = FakeLlm("{}")

        sheet, warning = await ExtractProjectSheetService(llm).execute(b"%PDF" + b"0" * MAX_MODEL_DOCUMENT_BYTES)

        assert (sheet, llm.calls) == (None, [])
        assert "demasiado grande" in warning
