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
from src.modules.plan_sheet.repositories.save_plan_entity_repository import SavePlanEntityRepository
from src.modules.plan_sheet.routes.plan_sheet_dependencies import editable_project
from src.modules.plan_sheet.services.update_plan_sheet_service import UpdatePlanSheetService
from src.modules.project.repositories.list_zones_repository import ListZonesRepository
from src.shared.schemas.plan_sheet_schemas import PlanSheetSchema, UpdatePlanSheetSchema

router = APIRouter(tags=["plan-sheets"])


@router.patch(
    "/projects/{project_id}/sheets/{sheet_id}", response_model=PlanSheetSchema, status_code=status.HTTP_200_OK
)
async def update_plan_sheet(
    project_id: str,
    sheet_id: str,
    request: UpdatePlanSheetSchema,
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.PLAN, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> PlanSheetSchema:
    return await UpdatePlanSheetService(
        editable_project(session),
        FindPlanSheetRepository(session),
        SavePlanEntityRepository(session),
        ListSheetLayersRepository(session),
        ListZonesRepository(session),
    ).execute(principal.tenant_id, project_id, sheet_id, request, datetime.now(timezone.utc))
