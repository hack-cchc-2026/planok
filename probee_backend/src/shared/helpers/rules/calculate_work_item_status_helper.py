from datetime import date

from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.result_enum import Result
from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.helpers.rules.find_current_evidence_helper import find_current_evidence
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.work_item_schema import WorkItemSchema


def calculate_work_item_status(
    work_item: WorkItemSchema,
    evidences: list[EvidenceSchema],
    today: date,
) -> WorkItemStatus:
    current_evidence = find_current_evidence(evidences)

    if current_evidence is not None and current_evidence.result == Result.COMPLIES:
        return WorkItemStatus.COMPLETED

    if work_item.planned_date < today:
        return WorkItemStatus.LATE

    if current_evidence is not None and current_evidence.result == Result.OBSERVED:
        return WorkItemStatus.OBSERVED

    has_pending_evidence = any(
        evidence.status == EvidenceStatus.PENDING for evidence in evidences
    )

    if has_pending_evidence:
        return WorkItemStatus.IN_REVIEW

    return WorkItemStatus.PENDING
