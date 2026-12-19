from datetime import datetime

from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.plan_sheet.repositories.find_plan_sheet_repository import FindPlanSheetRepository
from src.modules.plan_sheet.repositories.list_sheet_layers_repository import ListSheetLayersRepository
from src.modules.plan_sheet.repositories.save_plan_entity_repository import SavePlanEntityRepository
from src.modules.plan_sheet.services.find_editable_project_service import FindEditableProjectService
from src.modules.project.repositories.list_zones_repository import ListZonesRepository
from src.shared.constants.plan_sheet_constants import SHEET_NOT_FOUND_MESSAGE
from src.shared.helpers.plans.build_plan_sheet_schema_helper import build_plan_sheet_schema
from src.shared.schemas.plan_sheet_schemas import PlanSheetSchema, UpdatePlanSheetSchema


class UpdatePlanSheetService:
    """Cambia el nombre, el código o los pisos que cubre la lámina."""

    def __init__(
        self,
        find_editable_project_service: FindEditableProjectService,
        find_plan_sheet_repository: FindPlanSheetRepository,
        save_plan_entity_repository: SavePlanEntityRepository,
        list_sheet_layers_repository: ListSheetLayersRepository,
        list_zones_repository: ListZonesRepository,
    ):
        self.find_editable_project_service = find_editable_project_service
        self.find_plan_sheet_repository = find_plan_sheet_repository
        self.save_plan_entity_repository = save_plan_entity_repository
        self.list_sheet_layers_repository = list_sheet_layers_repository
        self.list_zones_repository = list_zones_repository

    async def execute(
        self, tenant_id: str, project_id: str, sheet_id: str, changes: UpdatePlanSheetSchema, now: datetime
    ) -> PlanSheetSchema:
        await self.find_editable_project_service.execute(tenant_id, project_id)
        sheet = await self.find_plan_sheet_repository.execute(tenant_id, project_id, sheet_id)
        if sheet is None:
            raise NotFoundException(SHEET_NOT_FOUND_MESSAGE)

        sent = changes.model_fields_set
        if "name" in sent and changes.name:
            sheet.name = changes.name
        if "code" in sent:
            sheet.code = changes.code or None
        if "levels" in sent and changes.levels is not None:
            sheet.levels = sorted(set(changes.levels))
        sheet = await self.save_plan_entity_repository.execute(sheet)

        layers = await self.list_sheet_layers_repository.execute(tenant_id, project_id)
        zones = await self.list_zones_repository.execute(tenant_id, project_id)
        return build_plan_sheet_schema(sheet, layers, zones, now)
