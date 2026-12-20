from datetime import datetime

from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.flag_enum import Flag
from src.shared.enums.result_enum import Result
from src.shared.schemas.api_schema import ApiSchema
from src.shared.schemas.evidence_media_schema import EvidenceMediaSchema
from src.shared.schemas.photo_schema import PhotoSchema


class EvidenceSchema(ApiSchema):
    id: str
    work_item_id: str
    auditor: str
    # Empresa de quien registró y de quien revisó, como era en ese momento.
    auditor_company: str | None = None
    photos: list[PhotoSchema]
    media: list[EvidenceMediaSchema] = []

    result: Result
    # Lo que declaró el auditor, si quien revisó confirmó con otro resultado.
    declared_result: Result | None = None
    criteria_met: list[str]
    comment: str
    flags: list[Flag]

    status: EvidenceStatus
    registered_at: datetime
    reviewed_by: str | None = None
    reviewed_by_company: str | None = None
    reviewed_at: datetime | None = None
    rejection_reason: str | None = None
    # Solo en proyectos que se pagan por avance parcial.
    progress_pct: float | None = None
