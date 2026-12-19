from datetime import date

from src.shared.schemas.work_item_schema import WorkItemSchema


def calculate_planned_progress(work_items: list[WorkItemSchema], on_date: date) -> int:
    return sum(
        work_item.weight_pct
        for work_item in work_items
        if work_item.planned_date <= on_date
    )
