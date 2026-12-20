from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.modules.plan_sheet.repositories.delete_plan_entity_repository import DeletePlanEntityRepository
from src.modules.plan_sheet.repositories.find_plan_sheet_repository import FindPlanSheetRepository
from src.modules.plan_sheet.repositories.find_sheet_layer_repository import FindSheetLayerRepository
from src.modules.plan_sheet.routes.plan_sheet_dependencies import editable_project, zone_work_item_counts
from src.modules.plan_sheet.services.delete_plan_entity_service import DeletePlanEntityService
from src.modules.project.repositories.list_zones_repository import ListZonesRepository

router = APIRouter(tags=["plan-sheets"])


def _service(session: AsyncSession) -> DeletePlanEntityService:
    return DeletePlanEntityService(
        editable_project(session),
        FindPlanSheetRepository(session),
        FindSheetLayerRepository(session),
        ListZonesRepository(session),
        zone_work_item_counts(session),
        DeletePlanEntityRepository(session),
    )


@router.delete("/projects/{project_id}/sheets/{sheet_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_plan_sheet(
    project_id: str,
    sheet_id: str,
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.PLAN, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> None:
    await _service(session).execute(principal.tenant_id, project_id, sheet_id)


@router.delete("/projects/{project_id}/sheets/{sheet_id}/layers/{layer_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_sheet_layer(
    project_id: str,
    sheet_id: str,
    layer_id: str,
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.PLAN, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> None:
    await _service(session).execute(principal.tenant_id, project_id, sheet_id, layer_id)
