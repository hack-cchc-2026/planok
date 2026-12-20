from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.modules.plan_sheet.repositories.list_plan_sheets_repository import ListPlanSheetsRepository
from src.modules.plan_sheet.repositories.list_sheet_layers_repository import ListSheetLayersRepository
from src.modules.plan_sheet.services.list_plan_sheets_service import ListPlanSheetsService
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.project.repositories.list_zones_repository import ListZonesRepository
from src.shared.schemas.plan_sheet_schemas import PlanSheetSchema

router = APIRouter(tags=["plan-sheets"])


@router.get("/projects/{project_id}/sheets", response_model=list[PlanSheetSchema], status_code=status.HTTP_200_OK)
async def list_plan_sheets(
    project_id: str,
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.PLAN, PermissionAction.READ)),
    session: AsyncSession = Depends(get_session),
) -> list[PlanSheetSchema]:
    return await ListPlanSheetsService(
        FindProjectRepository(session),
        ListPlanSheetsRepository(session),
        ListSheetLayersRepository(session),
        ListZonesRepository(session),
    ).execute(principal.tenant_id, project_id, datetime.now(timezone.utc))
