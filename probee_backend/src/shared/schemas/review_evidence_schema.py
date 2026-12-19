from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.schemas.api_schema import ApiSchema


class ReviewEvidenceSchema(ApiSchema):
    status: EvidenceStatus
    rejection_reason: str | None = None
