from datetime import datetime
from uuid import uuid4

from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.plan_sheet.repositories.count_zone_work_items_repository import CountZoneWorkItemsRepository
from src.modules.plan_sheet.repositories.find_plan_sheet_repository import FindPlanSheetRepository
from src.modules.plan_sheet.repositories.list_sheet_layers_repository import ListSheetLayersRepository
from src.modules.plan_sheet.repositories.replace_sheet_zones_repository import ReplaceSheetZonesRepository
from src.modules.plan_sheet.services.find_editable_project_service import FindEditableProjectService
from src.modules.project.models.zone_model import Zone
from src.modules.project.repositories.list_zones_repository import ListZonesRepository
from src.shared.constants.plan_sheet_constants import (
    SHEET_NOT_FOUND_MESSAGE,
    ZONE_DUPLICATE_MESSAGE,
    ZONE_IN_USE_MESSAGE,
    ZONE_NOT_FOUND_MESSAGE,
)
from src.shared.helpers.plans.build_plan_sheet_schema_helper import build_plan_sheet_schema
from src.shared.helpers.plans.validate_zone_rect_helper import validate_zone_rect
from src.shared.schemas.plan_sheet_schemas import PlanSheetSchema, ReplaceSheetZonesSchema


class ReplaceSheetZonesService:
    """Guarda los recintos dibujados sobre la lámina. Los que faltan se borran si no tienen partidas."""

    def __init__(
        self,
        find_editable_project_service: FindEditableProjectService,
        find_plan_sheet_repository: FindPlanSheetRepository,
        list_zones_repository: ListZonesRepository,
        count_zone_work_items_repository: CountZoneWorkItemsRepository,
        replace_sheet_zones_repository: ReplaceSheetZonesRepository,
        list_sheet_layers_repository: ListSheetLayersRepository,
    ):
        self.find_editable_project_service = find_editable_project_service
        self.find_plan_sheet_repository = find_plan_sheet_repository
        self.list_zones_repository = list_zones_repository
        self.count_zone_work_items_repository = count_zone_work_items_repository
        self.replace_sheet_zones_repository = replace_sheet_zones_repository
        self.list_sheet_layers_repository = list_sheet_layers_repository

    async def execute(
        self, tenant_id: str, project_id: str, sheet_id: str, request: ReplaceSheetZonesSchema, now: datetime
    ) -> PlanSheetSchema:
        await self.find_editable_project_service.execute(tenant_id, project_id)
        sheet = await self.find_plan_sheet_repository.execute(tenant_id, project_id, sheet_id)
        if sheet is None:
            raise NotFoundException(SHEET_NOT_FOUND_MESSAGE)

        current = {
            zone.id: zone
            for zone in await self.list_zones_repository.execute(tenant_id, project_id)
            if zone.sheet_id == sheet_id
        }
        sent_ids = [zone.id for zone in request.zones if zone.id]
        if len(sent_ids) != len(set(sent_ids)):
            raise BadRequestException(ZONE_DUPLICATE_MESSAGE, "zones")
        if any(zone_id not in current for zone_id in sent_ids):
            raise NotFoundException(ZONE_NOT_FOUND_MESSAGE)

        removed = [zone for zone_id, zone in current.items() if zone_id not in sent_ids]
        counts = await self.count_zone_work_items_repository.execute(tenant_id, project_id)
        for zone in removed:
            if counts.get(zone.id):
                raise ConflictException(ZONE_IN_USE_MESSAGE.format(name=zone.name))

        zones = []
        for item in request.zones:
            validate_zone_rect(item.name, item.floor_plan)
            zones.append(
                Zone(
                    tenant_id=tenant_id,
                    project_id=project_id,
                    id=item.id or f"R-{uuid4().hex[:8]}",
                    name=item.name,
                    floor_plan=item.floor_plan.model_dump(by_alias=False),
                    sheet_id=sheet_id,
                )
            )
        await self.replace_sheet_zones_repository.execute(sheet, [zone.id for zone in removed], zones)

        layers = await self.list_sheet_layers_repository.execute(tenant_id, project_id)
        saved = await self.list_zones_repository.execute(tenant_id, project_id)
        return build_plan_sheet_schema(sheet, layers, saved, now)
