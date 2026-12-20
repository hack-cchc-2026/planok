from datetime import datetime

from src.modules.evidence.repositories.list_evidences_repository import ListEvidencesRepository
from src.modules.project.repositories.list_projects_repository import ListProjectsRepository
from src.modules.project.repositories.list_work_items_repository import ListWorkItemsRepository
from src.shared.enums.payment_mode_enum import PaymentMode
from src.shared.enums.project_status_enum import ProjectStatus
from src.shared.helpers.evidence.get_utc_now_helper import get_utc_now
from src.shared.helpers.project.basis_points_to_percent_helper import basis_points_to_percent
from src.shared.helpers.project.build_project_schema_helper import build_project_schema
from src.shared.helpers.project.filter_visible_projects_helper import filter_visible_projects
from src.shared.helpers.project.calculate_project_progress_helper import calculate_project_progress
from src.shared.helpers.project.resolve_project_today_helper import resolve_project_today
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.project_summary_schema import ProjectSummarySchema
from src.shared.schemas.work_item_schema import WorkItemSchema


class ListProjectsService:
    """Proyectos de la organización con su avance real y planificado a la fecha de trabajo de cada uno."""

    def __init__(
        self,
        list_projects_repository: ListProjectsRepository,
        list_work_items_repository: ListWorkItemsRepository,
        list_evidences_repository: ListEvidencesRepository,
    ):
        self.list_projects_repository = list_projects_repository
        self.list_work_items_repository = list_work_items_repository
        self.list_evidences_repository = list_evidences_repository

    async def execute(
        self,
        tenant_id: str,
        now: datetime | None = None,
        visible_project_ids: set[str] | None = None,
    ) -> list[ProjectSummarySchema]:
        current_time = now or get_utc_now()
        summaries = []
        projects = filter_visible_projects(await self.list_projects_repository.execute(tenant_id), visible_project_ids)

        for project_model in projects:
            project = build_project_schema(project_model)
            today = resolve_project_today(project, current_time)
            work_items = [
                WorkItemSchema.model_validate(item)
                for item in await self.list_work_items_repository.execute(tenant_id, project.id)
            ]
            evidences = [
                EvidenceSchema.model_validate(item)
                for item in await self.list_evidences_repository.execute(tenant_id, project.id)
            ]
            actual_bp, planned_bp = calculate_project_progress(work_items, evidences, today)
            summaries.append(
                ProjectSummarySchema(
                    id=project.id,
                    name=project.name,
                    status=ProjectStatus(project.status),
                    cutoff_date=project.cutoff_date,
                    address=project.address,
                    start_date=project.start_date,
                    end_date=project.end_date,
                    today=today,
                    work_item_count=len(work_items),
                    actual_progress=basis_points_to_percent(actual_bp),
                    planned_progress=basis_points_to_percent(planned_bp),
                    payment_mode=PaymentMode(getattr(project, "payment_mode", None) or PaymentMode.MILESTONE.value),
                    has_geofence=project.has_geofence,
                    geofence_source=project.geofence_source,
                    geofence_label=project.geofence_label,
                )
            )

        return summaries
