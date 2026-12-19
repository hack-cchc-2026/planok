from datetime import datetime

from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.flag_enum import Flag
from src.shared.enums.result_enum import Result
from src.shared.schemas.api_schema import ApiSchema
from src.shared.schemas.photo_schema import PhotoSchema


class EvidenceSchema(ApiSchema):
    id: str
    work_item_id: str
    auditor: str
    photos: list[PhotoSchema]

    result: Result
    criteria_met: list[str]
    comment: str
    flags: list[Flag]

    status: EvidenceStatus
    registered_at: datetime
    reviewed_by: str | None = None
    reviewed_at: datetime | None = None
    rejection_reason: str | None = None
