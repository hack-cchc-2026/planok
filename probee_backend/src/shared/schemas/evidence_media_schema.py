from datetime import datetime

from src.shared.schemas.api_schema import ApiSchema


class EvidenceMediaSchema(ApiSchema):
    url: str
    media_type: str
    kind: str
    filename: str
    size_bytes: int
    sha256: str
    added_by: str
    added_at: datetime
