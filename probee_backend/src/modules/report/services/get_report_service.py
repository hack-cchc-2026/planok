from datetime import datetime

from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.dashboard.services.get_dashboard_service import GetDashboardService
from src.modules.evidence.repositories.list_evidences_repository import (
    ListEvidencesRepository,
)
from src.modules.project.repositories.find_project_repository import (
    FindProjectRepository,
)
from src.modules.project.repositories.list_work_items_repository import (
    ListWorkItemsRepository,
)
from src.modules.project.repositories.list_zones_repository import ListZonesRepository
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.helpers.evidence.get_utc_now_helper import get_utc_now
from src.shared.helpers.project.build_project_schema_helper import build_project_schema
from src.shared.helpers.project.resolve_project_today_helper import resolve_project_today
from src.shared.helpers.report.build_report_findings_helper import build_report_findings
from src.shared.helpers.report.calculate_zone_progress_helper import (
    calculate_zone_progress,
)
from src.shared.helpers.report.count_work_items_by_status_helper import (
    count_work_items_by_status,
)
from src.shared.helpers.report.list_backing_evidences_helper import (
    list_backing_evidences,
)
from src.shared.helpers.rules.map_current_evidences_helper import map_current_evidences
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.report_schema import ReportSchema
from src.shared.schemas.work_item_schema import WorkItemSchema
from src.shared.schemas.zone_schema import ZoneSchema


class GetReportService:
    def __init__(
        self,
        get_dashboard_service: GetDashboardService,
        find_project_repository: FindProjectRepository,
        list_zones_repository: ListZonesRepository,
        list_work_items_repository: ListWorkItemsRepository,
        list_evidences_repository: ListEvidencesRepository,
    ):
        self.get_dashboard_service = get_dashboard_service
        self.find_project_repository = find_project_repository
        self.list_zones_repository = list_zones_repository
        self.list_work_items_repository = list_work_items_repository
        self.list_evidences_repository = list_evidences_repository

    async def execute(
        self,
        tenant_id: str,
        project_id: str,
        generated_by: str,
        now: datetime | None = None,
    ) -> ReportSchema:
        project_model = await self.find_project_repository.execute(tenant_id, project_id)
        if project_model is None:
            raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)

        now = now or get_utc_now()
        project = build_project_schema(project_model)
        today = resolve_project_today(project, now)
        dashboard = await self.get_dashboard_service.execute(tenant_id, project_id, now)

        zone_models = await self.list_zones_repository.execute(tenant_id, project_id)
        work_item_models = await self.list_work_items_repository.execute(tenant_id, project_id)
        evidence_models = await self.list_evidences_repository.execute(tenant_id, project_id)

        zones = [ZoneSchema.model_validate(item) for item in zone_models]
        work_items = [WorkItemSchema.model_validate(item) for item in work_item_models]
        evidences = [EvidenceSchema.model_validate(item) for item in evidence_models]
        current_evidences = map_current_evidences(evidences)

        return ReportSchema(
            project_name=project.name,
            today=today,
            generated_by=generated_by,
            planned_progress=dashboard.planned_progress,
            actual_progress=dashboard.actual_progress,
            deviation_points=dashboard.deviation_points,
            deviation_days=dashboard.deviation_days,
            curve=dashboard.curve,
            zones=calculate_zone_progress(
                zones, work_items, dashboard.statuses, today
            ),
            status_counts=count_work_items_by_status(dashboard.statuses),
            late_work_items=dashboard.late_work_items,
            status_notes=dashboard.status_notes,
            findings=build_report_findings(evidences, work_items, current_evidences),
            backing_evidences=list_backing_evidences(
                work_items, dashboard.statuses, current_evidences
            ),
        )
