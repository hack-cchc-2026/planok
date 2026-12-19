from datetime import date

from src.shared.helpers.rules.calculate_actual_progress_helper import calculate_actual_progress
from src.shared.helpers.rules.calculate_planned_progress_helper import calculate_planned_progress
from src.shared.helpers.rules.calculate_work_item_statuses_helper import calculate_work_item_statuses
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.work_item_schema import WorkItemSchema


def calculate_project_progress(
    work_items: list[WorkItemSchema],
    evidences: list[EvidenceSchema],
    today: date,
) -> tuple[int, int]:
    """Avance real y planificado del proyecto a la fecha de trabajo, en puntos base (RN-2 y RN-3)."""
    statuses = calculate_work_item_statuses(work_items, evidences, today)
    return calculate_actual_progress(work_items, statuses), calculate_planned_progress(work_items, today)
