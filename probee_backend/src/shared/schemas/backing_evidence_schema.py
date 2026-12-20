from datetime import datetime

from src.shared.schemas.api_schema import ApiSchema


class BackingEvidenceSchema(ApiSchema):
    evidence_id: str
    work_item_id: str
    work_item_name: str
    zone_id: str | None = None
    photo_url: str
    reviewed_by: str | None = None
    reviewed_by_company: str | None = None
    verified_at: datetime
