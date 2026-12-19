from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.plan_sheet.repositories.save_work_item_repository import SaveWorkItemRepository
from src.modules.plan_sheet.services.find_editable_project_service import FindEditableProjectService
from src.modules.project.repositories.find_work_item_by_id_repository import FindWorkItemByIdRepository
from src.modules.project.repositories.list_zones_repository import ListZonesRepository
from src.shared.constants.plan_sheet_constants import WORK_ITEM_NOT_FOUND_MESSAGE, ZONE_NOT_FOUND_MESSAGE
from src.shared.schemas.work_item_schema import WorkItemSchema


class AssignWorkItemZoneService:
    """Ubica una partida en un recinto de su lámina, o la deja para todo su piso."""

    def __init__(
        self,
        find_editable_project_service: FindEditableProjectService,
        find_work_item_by_id_repository: FindWorkItemByIdRepository,
        list_zones_repository: ListZonesRepository,
        save_work_item_repository: SaveWorkItemRepository,
    ):
        self.find_editable_project_service = find_editable_project_service
        self.find_work_item_by_id_repository = find_work_item_by_id_repository
        self.list_zones_repository = list_zones_repository
        self.save_work_item_repository = save_work_item_repository

    async def execute(self, tenant_id: str, project_id: str, work_item_id: str, zone_id: str | None) -> WorkItemSchema:
        await self.find_editable_project_service.execute(tenant_id, project_id)
        work_item = await self.find_work_item_by_id_repository.execute(tenant_id, project_id, work_item_id)
        if work_item is None:
            raise NotFoundException(WORK_ITEM_NOT_FOUND_MESSAGE)
        if zone_id is not None:
            zones = await self.list_zones_repository.execute(tenant_id, project_id)
            if all(zone.id != zone_id for zone in zones):
                raise NotFoundException(ZONE_NOT_FOUND_MESSAGE)

        work_item.zone_id = zone_id
        return WorkItemSchema.model_validate(await self.save_work_item_repository.execute(work_item))
