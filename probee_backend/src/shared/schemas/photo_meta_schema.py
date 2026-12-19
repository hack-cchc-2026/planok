from datetime import datetime

from pydantic import Field

from src.shared.schemas.api_schema import ApiSchema


class PhotoMetaSchema(ApiSchema):
    hash: str
    lat: float | None = Field(default=None, ge=-90, le=90)
    lon: float | None = Field(default=None, ge=-180, le=180)
    captured_at: datetime
