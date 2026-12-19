from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.enums.work_item_status_note_enum import WorkItemStatusNote
from src.shared.schemas.api_schema import ApiSchema
from src.shared.schemas.curve_point_schema import CurvePointSchema
from src.shared.schemas.late_work_item_schema import LateWorkItemSchema


class DashboardSchema(ApiSchema):
    # Porcentajes con dos decimales, calculados desde los pesos en centésimas de punto.
    actual_progress: float
    planned_progress: float
    deviation_points: float
    deviation_days: float

    curve: list[CurvePointSchema]
    late_work_items: list[LateWorkItemSchema]
    statuses: dict[str, WorkItemStatus]
    status_notes: dict[str, list[WorkItemStatusNote]]
