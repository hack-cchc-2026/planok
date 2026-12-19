from datetime import datetime

from src.shared.schemas.api_schema import ApiSchema


class StoredFileSchema(ApiSchema):
    id: str
    category: str
    kind: str
    filename: str
    content_type: str
    size_bytes: int
    description: str
    summary: dict
    uploaded_by_name: str
    created_at: datetime
    url: str
