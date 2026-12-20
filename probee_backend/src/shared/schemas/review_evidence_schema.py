from pydantic import Field

from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.result_enum import Result
from src.shared.schemas.api_schema import ApiSchema


class ReviewEvidenceSchema(ApiSchema):
    status: EvidenceStatus
    rejection_reason: str | None = None
    # Solo al confirmar: el resultado final de la partida si quien revisa no coincide con el del auditor.
    result: Result | None = None
    # Al aprobar en un proyecto que paga por avance parcial: % de la partida que se ve ejecutado (0 a 100).
    progress_pct: float | None = Field(default=None, ge=0, le=100)
