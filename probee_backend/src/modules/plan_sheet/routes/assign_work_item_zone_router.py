from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.modules.plan_sheet.repositories.save_work_item_repository import SaveWorkItemRepository
from src.modules.plan_sheet.routes.plan_sheet_dependencies import editable_project
from src.modules.plan_sheet.services.assign_work_item_zone_service import AssignWorkItemZoneService
from src.modules.project.repositories.find_work_item_by_id_repository import FindWorkItemByIdRepository
from src.modules.project.repositories.list_zones_repository import ListZonesRepository
from src.shared.schemas.plan_sheet_schemas import AssignWorkItemZoneSchema
from src.shared.schemas.work_item_schema import WorkItemSchema

router = APIRouter(tags=["plan-sheets"])


@router.patch(
    "/projects/{project_id}/work-items/{work_item_id}/zone",
    response_model=WorkItemSchema,
    status_code=status.HTTP_200_OK,
)
async def assign_work_item_zone(
    project_id: str,
    work_item_id: str,
    request: AssignWorkItemZoneSchema,
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.PLAN, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> WorkItemSchema:
    return await AssignWorkItemZoneService(
        editable_project(session),
        FindWorkItemByIdRepository(session),
        ListZonesRepository(session),
        SaveWorkItemRepository(session),
    ).execute(principal.tenant_id, project_id, work_item_id, request.zone_id)
