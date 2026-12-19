from datetime import datetime

from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.schemas.api_schema import ApiSchema


class EvidenceReviewSchema(ApiSchema):
    status: EvidenceStatus
    reviewed_by: str | None = None
    reviewed_at: datetime | None = None
    rejection_reason: str | None = None
