from datetime import datetime

from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.plan_sheet.repositories.list_plan_sheets_repository import ListPlanSheetsRepository
from src.modules.plan_sheet.repositories.list_sheet_layers_repository import ListSheetLayersRepository
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.project.repositories.list_zones_repository import ListZonesRepository
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.helpers.plans.build_plan_sheet_schema_helper import build_plan_sheet_schema
from src.shared.schemas.plan_sheet_schemas import PlanSheetSchema


class ListPlanSheetsService:
    def __init__(
        self,
        find_project_repository: FindProjectRepository,
        list_plan_sheets_repository: ListPlanSheetsRepository,
        list_sheet_layers_repository: ListSheetLayersRepository,
        list_zones_repository: ListZonesRepository,
    ):
        self.find_project_repository = find_project_repository
        self.list_plan_sheets_repository = list_plan_sheets_repository
        self.list_sheet_layers_repository = list_sheet_layers_repository
        self.list_zones_repository = list_zones_repository

    async def execute(self, tenant_id: str, project_id: str, now: datetime) -> list[PlanSheetSchema]:
        if await self.find_project_repository.execute(tenant_id, project_id) is None:
            raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)

        sheets = await self.list_plan_sheets_repository.execute(tenant_id, project_id)
        layers = await self.list_sheet_layers_repository.execute(tenant_id, project_id)
        zones = await self.list_zones_repository.execute(tenant_id, project_id)
        return [build_plan_sheet_schema(sheet, layers, zones, now) for sheet in sheets]
