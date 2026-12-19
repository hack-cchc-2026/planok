from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.enums.work_item_status_note_enum import WorkItemStatusNote
from src.shared.helpers.rules.calculate_work_item_status_notes_helper import (
    calculate_work_item_status_notes,
)
from src.shared.helpers.rules.group_evidences_by_work_item_helper import (
    group_evidences_by_work_item,
)
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.work_item_schema import WorkItemSchema


def map_work_item_status_notes(
    work_items: list[WorkItemSchema],
    evidences: list[EvidenceSchema],
    statuses: dict[str, WorkItemStatus],
) -> dict[str, list[WorkItemStatusNote]]:
    grouped_evidences = group_evidences_by_work_item(evidences)
    status_notes: dict[str, list[WorkItemStatusNote]] = {}

    for work_item in work_items:
        notes = calculate_work_item_status_notes(
            statuses[work_item.id],
            grouped_evidences.get(work_item.id, []),
        )

        if notes:
            status_notes[work_item.id] = notes

    return status_notes
