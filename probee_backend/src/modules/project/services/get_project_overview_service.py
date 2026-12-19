from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.project.repositories.find_project_repository import (
    FindProjectRepository,
)
from src.modules.project.repositories.list_work_items_repository import (
    ListWorkItemsRepository,
)
from src.modules.project.repositories.list_zones_repository import ListZonesRepository
from src.shared.helpers.project.build_project_schema_helper import build_project_schema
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

    async def execute(self, tenant_id: str) -> ProjectOverviewSchema:
        project = await self.find_project_repository.execute(tenant_id)

        if project is None:
            raise NotFoundException("No hay un proyecto cargado")

        zones = await self.list_zones_repository.execute(tenant_id)
        work_items = await self.list_work_items_repository.execute(tenant_id)

        return ProjectOverviewSchema(
            project=build_project_schema(project),
            zones=[ZoneSchema.model_validate(zone) for zone in zones],
            work_items=[WorkItemSchema.model_validate(item) for item in work_items],
        )
