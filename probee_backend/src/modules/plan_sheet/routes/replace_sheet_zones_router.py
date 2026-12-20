from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.modules.plan_sheet.repositories.find_plan_sheet_repository import FindPlanSheetRepository
from src.modules.plan_sheet.repositories.list_sheet_layers_repository import ListSheetLayersRepository
from src.modules.plan_sheet.repositories.replace_sheet_zones_repository import ReplaceSheetZonesRepository
from src.modules.plan_sheet.routes.plan_sheet_dependencies import editable_project, zone_work_item_counts
from src.modules.plan_sheet.services.replace_sheet_zones_service import ReplaceSheetZonesService
from src.modules.project.repositories.list_zones_repository import ListZonesRepository
from src.shared.schemas.plan_sheet_schemas import PlanSheetSchema, ReplaceSheetZonesSchema

router = APIRouter(tags=["plan-sheets"])


@router.put(
    "/projects/{project_id}/sheets/{sheet_id}/zones", response_model=PlanSheetSchema, status_code=status.HTTP_200_OK
)
async def replace_sheet_zones(
    project_id: str,
    sheet_id: str,
    request: ReplaceSheetZonesSchema,
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.PLAN, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> PlanSheetSchema:
    return await ReplaceSheetZonesService(
        editable_project(session),
        FindPlanSheetRepository(session),
        ListZonesRepository(session),
        zone_work_item_counts(session),
        ReplaceSheetZonesRepository(session),
        ListSheetLayersRepository(session),
    ).execute(principal.tenant_id, project_id, sheet_id, request, datetime.now(timezone.utc))
