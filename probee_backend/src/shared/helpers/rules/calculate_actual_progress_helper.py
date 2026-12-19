from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.schemas.work_item_schema import WorkItemSchema


def calculate_actual_progress(
    work_items: list[WorkItemSchema],
    statuses: dict[str, WorkItemStatus],
) -> int:
    return sum(
        work_item.weight_pct
        for work_item in work_items
        if statuses[work_item.id] == WorkItemStatus.COMPLETED
    )
