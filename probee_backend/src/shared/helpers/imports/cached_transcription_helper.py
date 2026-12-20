from src.shared.schemas.pdf_transcription_schemas import PdfTranscriptionSchema

# Lo que el modelo transcribió de un presupuesto o una Gantt en PDF se guarda en el resumen del archivo:
# reabrir la propuesta o aplicarla no vuelve a llamar al modelo.
PDF_TRANSCRIPTION_KEY = "pdfTranscription"


def cached_transcription(summary: dict | None, kind: str) -> PdfTranscriptionSchema | None:
    cached = (summary or {}).get(PDF_TRANSCRIPTION_KEY)
    if not cached or cached.get("kind") != kind:
        return None
    return PdfTranscriptionSchema.model_validate(cached)
