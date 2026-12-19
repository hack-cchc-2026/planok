from datetime import datetime

from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.evidence.repositories.list_evidences_repository import (
    ListEvidencesRepository,
)
from src.modules.project.repositories.find_project_repository import (
    FindProjectRepository,
)
from src.modules.project.repositories.list_work_items_repository import (
    ListWorkItemsRepository,
)
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.helpers.evidence.get_utc_now_helper import get_utc_now
from src.shared.helpers.project.basis_points_to_percent_helper import basis_points_to_percent
from src.shared.helpers.project.build_project_schema_helper import build_project_schema
from src.shared.helpers.project.resolve_project_today_helper import resolve_project_today
from src.shared.helpers.rules.calculate_actual_progress_helper import (
    calculate_actual_progress,
)
from src.shared.helpers.rules.calculate_deviation_days_helper import (
    calculate_deviation_days,
)
from src.shared.helpers.rules.calculate_planned_progress_helper import (
    calculate_planned_progress,
)
from src.shared.helpers.rules.calculate_progress_curve_helper import (
    calculate_progress_curve,
)
from src.shared.helpers.rules.calculate_work_item_statuses_helper import (
    calculate_work_item_statuses,
)
from src.shared.helpers.rules.list_late_work_items_helper import list_late_work_items
from src.shared.helpers.rules.map_current_evidences_helper import map_current_evidences
from src.shared.helpers.rules.map_work_item_status_notes_helper import (
    map_work_item_status_notes,
)
from src.shared.schemas.dashboard_schema import DashboardSchema
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.work_item_schema import WorkItemSchema


class GetDashboardService:
    def __init__(
        self,
        find_project_repository: FindProjectRepository,
        list_work_items_repository: ListWorkItemsRepository,
        list_evidences_repository: ListEvidencesRepository,
    ):
        self.find_project_repository = find_project_repository
        self.list_work_items_repository = list_work_items_repository
        self.list_evidences_repository = list_evidences_repository

    async def execute(
        self,
        tenant_id: str,
        project_id: str,
        now: datetime | None = None,
    ) -> DashboardSchema:
        project_model = await self.find_project_repository.execute(tenant_id, project_id)

        if project_model is None:
            raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)

        project = build_project_schema(project_model)
        today = resolve_project_today(project, now or get_utc_now())

        work_item_models = await self.list_work_items_repository.execute(tenant_id, project_id)
        evidence_models = await self.list_evidences_repository.execute(tenant_id, project_id)

        work_items = [WorkItemSchema.model_validate(item) for item in work_item_models]
        evidences = [EvidenceSchema.model_validate(item) for item in evidence_models]

        statuses = calculate_work_item_statuses(work_items, evidences, today)
        current_evidences = map_current_evidences(evidences)

        planned_progress = calculate_planned_progress(work_items, today)
        actual_progress = calculate_actual_progress(work_items, statuses)
        deviation_days = calculate_deviation_days(
            work_items, statuses, current_evidences, today
        )

        return DashboardSchema(
            actual_progress=basis_points_to_percent(actual_progress),
            planned_progress=basis_points_to_percent(planned_progress),
            deviation_points=basis_points_to_percent(actual_progress - planned_progress),
            deviation_days=round(deviation_days, 1),
            curve=calculate_progress_curve(work_items, statuses, current_evidences, today),
            late_work_items=list_late_work_items(work_items, statuses, today),
            statuses=statuses,
            status_notes=map_work_item_status_notes(work_items, evidences, statuses),
        )
