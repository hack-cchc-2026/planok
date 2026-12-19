from datetime import date

from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.schemas.late_work_item_schema import LateWorkItemSchema
from src.shared.schemas.work_item_schema import WorkItemSchema


def list_late_work_items(
    work_items: list[WorkItemSchema],
    statuses: dict[str, WorkItemStatus],
    today: date,
) -> list[LateWorkItemSchema]:
    late_work_items = [
        LateWorkItemSchema(
            work_item_id=work_item.id,
            zone_id=work_item.zone_id,
            name=work_item.name,
            planned_date=work_item.planned_date,
            days_late=(today - work_item.planned_date).days,
        )
        for work_item in work_items
        if statuses[work_item.id] == WorkItemStatus.LATE
    ]

    return sorted(
        late_work_items,
        key=lambda late_work_item: (-late_work_item.days_late, late_work_item.work_item_id),
    )
