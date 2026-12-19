from src.shared.enums.flag_enum import Flag
from src.shared.enums.report_finding_kind_enum import ReportFindingKind
from src.shared.schemas.api_schema import ApiSchema


class ReportFindingSchema(ApiSchema):
    kind: ReportFindingKind
    evidence_id: str
    work_item_id: str
    work_item_name: str
    flag: Flag | None = None
    explanation: str
