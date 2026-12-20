import asyncio
import logging

from src.core.clients.llm_client import LlmClient, LlmUnavailableError
from src.shared.constants.project_import_constants import (
    MAX_PDF_IMPORT_BYTES,
    MAX_PDF_IMPORT_PAGES,
    MAX_PDF_TRANSCRIPTION_TOKENS,
    PDF_FAILED_MESSAGE,
    PDF_LABELS,
    PDF_MAX_ATTEMPTS,
    PDF_PAGES_PER_BATCH,
    PDF_TOO_LARGE_MESSAGE,
    PDF_UNREADABLE_MESSAGE,
)
from src.shared.helpers.imports.pdf_transcription_prompt_helper import (
    KIND_BUDGET,
    SYSTEM_PROMPTS,
    TranscribedBatch,
    build_transcription_request,
    parse_transcription_reply,
)
from src.shared.helpers.imports.read_pdf_pages_helper import PdfPage, read_pdf_pages
from src.shared.helpers.imports.page_numbers_helper import join_page_numbers
from src.shared.schemas.pdf_transcription_schemas import PdfTranscriptionSchema

logger = logging.getLogger(__name__)


def _message(template: str, kind: str, reason: str = "") -> str:
    label = PDF_LABELS[kind]
    return template.format(label=label, label_upper=label[0].upper() + label[1:], reason=reason)


class TranscribePdfService:
    """El modelo transcribe las filas de un presupuesto o una Gantt en PDF, por lotes de páginas.

    Solo transcribe: el resultado pasa después por los mismos armados y verificaciones del Excel.
    """

    def __init__(self, llm: LlmClient):
        self.llm = llm
        self.usage = {"calls": 0, "inputTokens": 0, "outputTokens": 0}

    async def execute(self, data: bytes, kind: str) -> tuple[PdfTranscriptionSchema | None, str | None]:
        """(transcripción, advertencia). Si no se pudo leer nada, la transcripción es None."""
        if len(data) > MAX_PDF_IMPORT_BYTES:
            return None, _message(PDF_TOO_LARGE_MESSAGE, kind)
        try:
            pages, total_pages = await asyncio.to_thread(read_pdf_pages, data, MAX_PDF_IMPORT_PAGES)
        except ValueError:
            return None, _message(PDF_UNREADABLE_MESSAGE, kind)
        if not pages:
            return None, _message(PDF_UNREADABLE_MESSAGE, kind)

        batches = [pages[start:start + PDF_PAGES_PER_BATCH] for start in range(0, len(pages), PDF_PAGES_PER_BATCH)]
        results: list[tuple[list[PdfPage], TranscribedBatch | None]] = []
        last_error = ""
        for batch in batches:
            transcribed, error = await self._transcribe(kind, batch)
            last_error = error or last_error
            results.append((batch, transcribed))

        read = [(batch, transcribed) for batch, transcribed in results if transcribed is not None]
        if not read:
            reason = f" ({last_error})" if last_error else ""
            return None, _message(PDF_FAILED_MESSAGE, kind, reason)

        transcription = PdfTranscriptionSchema(kind=kind, total_pages=total_pages)
        for batch, transcribed in read:
            transcription.pages_read.extend(page.number for page in batch)
            transcription.budget_rows.extend(transcribed.budget_rows)
            transcription.activities.extend(transcribed.activities)
            if transcription.direct_cost is None and transcribed.direct_cost is not None:
                transcription.direct_cost, transcription.direct_cost_page = transcribed.direct_cost, transcribed.direct_cost_page
            if transcription.parameters is None and transcribed.parameters is not None:
                transcription.parameters = transcribed.parameters
            if transcription.cutoff_date is None and transcribed.cutoff_date is not None:
                transcription.cutoff_date, transcription.cutoff_page = transcribed.cutoff_date, transcribed.cutoff_page

        transcription.warnings = self._warnings(kind, pages, total_pages, results)
        return transcription, None

    async def _transcribe(self, kind: str, batch: list[PdfPage]) -> tuple[TranscribedBatch | None, str | None]:
        error = None
        for _ in range(PDF_MAX_ATTEMPTS):
            try:
                response = await self.llm.converse(
                    SYSTEM_PROMPTS[kind], build_transcription_request(kind, batch), [], MAX_PDF_TRANSCRIPTION_TOKENS
                )
            except LlmUnavailableError as unavailable:
                error = unavailable.message
                continue
            usage = response.get("usage") or {}
            self.usage["calls"] += 1
            self.usage["inputTokens"] += int(usage.get("inputTokens") or 0)
            self.usage["outputTokens"] += int(usage.get("outputTokens") or 0)
            text = "".join(block.get("text", "") for block in response.get("message", {}).get("content", []))
            transcribed = parse_transcription_reply(kind, text, batch)
            if transcribed is not None:
                return transcribed, None
            logger.warning("PDF %s transcription without valid JSON (pages %s-%s)", kind, batch[0].number, batch[-1].number)
            error = "la respuesta no fue un JSON válido"
        return None, error

    @staticmethod
    def _warnings(kind: str, pages: list[PdfPage], total_pages: int, results: list) -> list[str]:
        label = PDF_LABELS[kind]
        warnings = []
        if total_pages > len(pages):
            warnings.append(
                f"{label[0].upper() + label[1:]} en PDF tiene {total_pages} páginas: se leyeron solo las primeras "
                f"{len(pages)}. Si faltan filas, sube {label} en Excel."
            )
        failed = [page.number for batch, transcribed in results if transcribed is None for page in batch]
        if failed:
            warnings.append(f"No pude leer {join_page_numbers(failed)} de {label}: revisa que no falten filas.")
        images = [page.number for page in pages if page.image is not None]
        if images:
            verb = "no trae texto y se leyó" if len(images) == 1 else "no traen texto y se leyeron"
            warnings.append(
                f"{join_page_numbers(images, capitalize=True)} de {label} {verb} como imagen: revisa sus números con más cuidado."
            )
        dropped = sum(transcribed.dropped for _, transcribed in results if transcribed is not None)
        if dropped:
            noun = "fila" if kind == KIND_BUDGET else "actividad"
            plural = "filas" if kind == KIND_BUDGET else "actividades"
            warnings.append(
                f"1 {noun} transcrita no tenía datos válidos y se omitió." if dropped == 1
                else f"{dropped} {plural} transcritas no tenían datos válidos y se omitieron."
            )
        return warnings
