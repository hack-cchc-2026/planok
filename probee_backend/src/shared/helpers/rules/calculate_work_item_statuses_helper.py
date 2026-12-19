from datetime import date

from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.helpers.rules.calculate_work_item_status_helper import (
    calculate_work_item_status,
)
from src.shared.helpers.rules.group_evidences_by_work_item_helper import (
    group_evidences_by_work_item,
)
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.work_item_schema import WorkItemSchema


def calculate_work_item_statuses(
    work_items: list[WorkItemSchema],
    evidences: list[EvidenceSchema],
    today: date,
) -> dict[str, WorkItemStatus]:
    grouped_evidences = group_evidences_by_work_item(evidences)

    return {
        work_item.id: calculate_work_item_status(
            work_item,
            grouped_evidences.get(work_item.id, []),
            today,
        )
        for work_item in work_items
    }
