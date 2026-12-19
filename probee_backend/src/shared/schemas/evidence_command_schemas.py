from datetime import datetime
from pydantic import Field

from src.shared.constants.evidence_constants import MAX_COMMENT_LENGTH, MAX_PHOTOS_PER_EVIDENCE
from src.shared.enums.result_enum import Result
from src.shared.schemas.api_schema import ApiSchema


class EvidencePhotoInputSchema(ApiSchema):
    file_id: str
    lat: float | None = Field(default=None, ge=-90, le=90)
    lon: float | None = Field(default=None, ge=-180, le=180)
    captured_at: datetime | None = None


class CreateEvidenceInputSchema(ApiSchema):
    work_item_id: str = Field(min_length=1, max_length=50)
    result: Result
    criteria_met: list[str] = Field(default_factory=list, max_length=10)
    comment: str = Field(default="", max_length=MAX_COMMENT_LENGTH)
    photos: list[EvidencePhotoInputSchema] = Field(min_length=1, max_length=MAX_PHOTOS_PER_EVIDENCE)
    progress_pct: float | None = None

