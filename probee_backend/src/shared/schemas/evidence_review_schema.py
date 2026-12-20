from datetime import datetime

from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.schemas.api_schema import ApiSchema


class EvidenceReviewSchema(ApiSchema):
    status: EvidenceStatus
    reviewed_by: str | None = None
    reviewed_by_company: str | None = None
    reviewed_at: datetime | None = None
    rejection_reason: str | None = None
    # Solo si quien revisa lo anota; sin él se mantiene el que trajo la evidencia.
    progress_pct: float | None = None
