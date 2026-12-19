from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.result_enum import Result
from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.enums.work_item_status_note_enum import WorkItemStatusNote
from src.shared.helpers.rules.find_current_evidence_helper import find_current_evidence
from src.shared.schemas.evidence_schema import EvidenceSchema


def calculate_work_item_status_notes(
    status: WorkItemStatus,
    evidences: list[EvidenceSchema],
) -> list[WorkItemStatusNote]:
    if status == WorkItemStatus.COMPLETED:
        return []

    notes = []
    current_evidence = find_current_evidence(evidences)

    if current_evidence is not None and current_evidence.result == Result.OBSERVED:
        notes.append(WorkItemStatusNote.OBSERVED)

    if any(evidence.status == EvidenceStatus.PENDING for evidence in evidences):
        notes.append(WorkItemStatusNote.IN_REVIEW)

    return [note for note in notes if note.value != status.value]
