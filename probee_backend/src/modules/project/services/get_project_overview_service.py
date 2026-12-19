from datetime import datetime

from src.core.exceptions.not_found_exception import NotFoundException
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
from src.shared.helpers.project.hide_contract_amounts_helper import hide_contract_amounts
from src.shared.helpers.project.resolve_project_today_helper import resolve_project_today
from src.shared.schemas.project_overview_schema import ProjectOverviewSchema
from src.shared.schemas.work_item_schema import WorkItemSchema
from src.shared.schemas.zone_schema import ZoneSchema


class GetProjectOverviewService:
    def __init__(
        self,
        find_project_repository: FindProjectRepository,
        list_zones_repository: ListZonesRepository,
        list_work_items_repository: ListWorkItemsRepository,
    ):
        self.find_project_repository = find_project_repository
        self.list_zones_repository = list_zones_repository
        self.list_work_items_repository = list_work_items_repository

    async def execute(
        self,
        tenant_id: str,
        project_id: str,
        now: datetime | None = None,
        show_amounts: bool = True,
    ) -> ProjectOverviewSchema:
        project_model = await self.find_project_repository.execute(tenant_id, project_id)

        if project_model is None:
            raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)

        project = build_project_schema(project_model)
        zones = await self.list_zones_repository.execute(tenant_id, project_id)
        work_items = await self.list_work_items_repository.execute(tenant_id, project_id)

        return ProjectOverviewSchema(
            project=project if show_amounts else hide_contract_amounts(project),
            today=resolve_project_today(project, now or get_utc_now()),
            zones=[ZoneSchema.model_validate(zone) for zone in zones],
            work_items=[WorkItemSchema.model_validate(item) for item in work_items],
        )
