from datetime import date

from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.helpers.project.basis_points_to_percent_helper import basis_points_to_percent
from src.shared.helpers.rules.calculate_planned_progress_helper import (
    calculate_planned_progress,
)
from src.shared.schemas.curve_point_schema import CurvePointSchema
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.work_item_schema import WorkItemSchema


def calculate_progress_curve(
    work_items: list[WorkItemSchema],
    statuses: dict[str, WorkItemStatus],
    current_evidences: dict[str, EvidenceSchema],
    today: date,
) -> list[CurvePointSchema]:
    verification_dates: dict[str, date] = {}

    for work_item in work_items:
        current_evidence = current_evidences.get(work_item.id)
        is_completed = statuses[work_item.id] == WorkItemStatus.COMPLETED

        if not is_completed or current_evidence is None:
            continue

        if current_evidence.reviewed_at is not None:
            verification_dates[work_item.id] = current_evidence.reviewed_at.date()

    curve_days = sorted(
        {work_item.planned_date for work_item in work_items}
        | set(verification_dates.values())
        | {today}
    )

    return [
        CurvePointSchema(
            day=curve_day,
            planned=basis_points_to_percent(calculate_planned_progress(work_items, curve_day)),
            actual=basis_points_to_percent(
                sum(
                    work_item.weight_bp
                    for work_item in work_items
                    if work_item.id in verification_dates
                    and verification_dates[work_item.id] <= curve_day
                )
            ),
        )
        for curve_day in curve_days
    ]
