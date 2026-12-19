from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_permission_guard import require_any_permission
from src.modules.dashboard.services.get_dashboard_service import GetDashboardService
from src.modules.evidence.repositories.list_evidences_repository import (
    ListEvidencesRepository,
)
from src.modules.project.repositories.find_project_repository import (
    FindProjectRepository,
)
from src.modules.project.repositories.list_work_items_repository import (
    ListWorkItemsRepository,
)
from src.shared.constants.permission_group_constants import DASHBOARD_VIEW_PERMISSIONS
from src.shared.schemas.dashboard_schema import DashboardSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["dashboard"])


@router.get(
    "/dashboard",
    response_model=DashboardSchema,
    status_code=status.HTTP_200_OK,
)
async def get_dashboard(
    principal: TenantPrincipalSchema = Depends(require_any_permission(*DASHBOARD_VIEW_PERMISSIONS)),
    session: AsyncSession = Depends(get_session),
) -> DashboardSchema:
    get_dashboard_service = GetDashboardService(
        FindProjectRepository(session),
        ListWorkItemsRepository(session),
        ListEvidencesRepository(session),
    )
    return await get_dashboard_service.execute(principal.tenant_id)
