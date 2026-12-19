from datetime import datetime

from src.shared.schemas.api_schema import ApiSchema


class PhotoSchema(ApiSchema):
    url: str
    hash: str
    perceptual_hash: str | None = None
    lat: float | None = None
    lon: float | None = None
    captured_at: datetime
