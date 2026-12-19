from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.plan_sheet.repositories.count_zone_work_items_repository import CountZoneWorkItemsRepository
from src.modules.plan_sheet.repositories.delete_plan_entity_repository import DeletePlanEntityRepository
from src.modules.plan_sheet.repositories.find_plan_sheet_repository import FindPlanSheetRepository
from src.modules.plan_sheet.repositories.find_sheet_layer_repository import FindSheetLayerRepository
from src.modules.plan_sheet.services.find_editable_project_service import FindEditableProjectService
from src.modules.project.repositories.list_zones_repository import ListZonesRepository
from src.shared.constants.plan_sheet_constants import (
    LAYER_NOT_FOUND_MESSAGE,
    SHEET_IN_USE_MESSAGE,
    SHEET_NOT_FOUND_MESSAGE,
)


class DeletePlanEntityService:
    """Borra una capa, o una lámina cuyos recintos no tengan partidas asignadas."""

    def __init__(
        self,
        find_editable_project_service: FindEditableProjectService,
        find_plan_sheet_repository: FindPlanSheetRepository,
        find_sheet_layer_repository: FindSheetLayerRepository,
        list_zones_repository: ListZonesRepository,
        count_zone_work_items_repository: CountZoneWorkItemsRepository,
        delete_plan_entity_repository: DeletePlanEntityRepository,
    ):
        self.find_editable_project_service = find_editable_project_service
        self.find_plan_sheet_repository = find_plan_sheet_repository
        self.find_sheet_layer_repository = find_sheet_layer_repository
        self.list_zones_repository = list_zones_repository
        self.count_zone_work_items_repository = count_zone_work_items_repository
        self.delete_plan_entity_repository = delete_plan_entity_repository

    async def execute(self, tenant_id: str, project_id: str, sheet_id: str, layer_id: str | None = None) -> None:
        await self.find_editable_project_service.execute(tenant_id, project_id)
        sheet = await self.find_plan_sheet_repository.execute(tenant_id, project_id, sheet_id)
        if sheet is None:
            raise NotFoundException(SHEET_NOT_FOUND_MESSAGE)

        if layer_id is not None:
            layer = await self.find_sheet_layer_repository.execute(tenant_id, project_id, sheet_id, layer_id)
            if layer is None:
                raise NotFoundException(LAYER_NOT_FOUND_MESSAGE)
            await self.delete_plan_entity_repository.execute(layer)
            return

        zones = await self.list_zones_repository.execute(tenant_id, project_id)
        counts = await self.count_zone_work_items_repository.execute(tenant_id, project_id)
        if any(counts.get(zone.id) for zone in zones if zone.sheet_id == sheet_id):
            raise ConflictException(SHEET_IN_USE_MESSAGE)
        await self.delete_plan_entity_repository.execute(sheet)
