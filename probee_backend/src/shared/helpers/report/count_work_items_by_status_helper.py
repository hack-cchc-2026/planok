from src.shared.enums.work_item_status_enum import WorkItemStatus


def count_work_items_by_status(
    statuses: dict[str, WorkItemStatus],
) -> dict[WorkItemStatus, int]:
    values = list(statuses.values())
    return {status: values.count(status) for status in WorkItemStatus}
