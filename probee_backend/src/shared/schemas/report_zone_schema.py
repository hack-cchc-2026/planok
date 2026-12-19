from src.shared.enums.zone_tone_enum import ZoneTone
from src.shared.schemas.api_schema import ApiSchema


class ReportZoneSchema(ApiSchema):
    zone_id: str
    name: str
    planned_pct: int
    actual_pct: int
    late_count: int
    tone: ZoneTone
