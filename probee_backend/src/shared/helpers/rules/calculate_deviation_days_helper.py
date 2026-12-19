from datetime import date

from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.work_item_schema import WorkItemSchema


def calculate_deviation_days(
    work_items: list[WorkItemSchema],
    statuses: dict[str, WorkItemStatus],
    current_evidences: dict[str, EvidenceSchema],
    today: date,
) -> float:
    weighted_deviation = 0
    total_weight = 0

    for work_item in work_items:
        if work_item.planned_date > today:
            continue

        verification_date = today
        current_evidence = current_evidences.get(work_item.id)
        is_completed = statuses[work_item.id] == WorkItemStatus.COMPLETED

        if is_completed and current_evidence is not None:
            if current_evidence.reviewed_at is not None:
                verification_date = current_evidence.reviewed_at.date()

        deviation = (verification_date - work_item.planned_date).days

        weighted_deviation += work_item.weight_pct * deviation
        total_weight += work_item.weight_pct

    if total_weight == 0:
        return 0.0

    return weighted_deviation / total_weight
