from datetime import date

from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.enums.work_item_status_note_enum import WorkItemStatusNote
from src.shared.schemas.api_schema import ApiSchema
from src.shared.schemas.backing_evidence_schema import BackingEvidenceSchema
from src.shared.schemas.curve_point_schema import CurvePointSchema
from src.shared.schemas.late_work_item_schema import LateWorkItemSchema
from src.shared.schemas.report_finding_schema import ReportFindingSchema
from src.shared.schemas.report_zone_schema import ReportZoneSchema


class ReportSchema(ApiSchema):
    project_name: str
    simulated_today: date
    generated_by: str
    planned_progress: float
    actual_progress: float
    deviation_points: float
    deviation_days: float
    curve: list[CurvePointSchema]
    zones: list[ReportZoneSchema]
    status_counts: dict[WorkItemStatus, int]
    late_work_items: list[LateWorkItemSchema]
    status_notes: dict[str, list[WorkItemStatusNote]]
    findings: list[ReportFindingSchema]
    backing_evidences: list[BackingEvidenceSchema]
