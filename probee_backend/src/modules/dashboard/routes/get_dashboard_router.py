from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_any_project_permission
from src.core.guards.require_permission_guard import require_any_permission
from src.modules.dashboard.services.get_dashboard_service import GetDashboardService
from src.modules.evidence.repositories.list_evidences_repository import (
    ListEvidencesRepository,
)
from src.modules.project.repositories.find_project_repository import (
    FindProjectRepository,
)
from src.modules.project.repositories.list_projects_repository import ListProjectsRepository
from src.modules.project.repositories.list_work_items_repository import (
    ListWorkItemsRepository,
)
from src.modules.project.services.resolve_default_project_service import (
    ResolveDefaultProjectService,
)
from src.shared.constants.permission_group_constants import DASHBOARD_VIEW_PERMISSIONS
from src.shared.schemas.dashboard_schema import DashboardSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["dashboard"])


def build_get_dashboard_service(session: AsyncSession) -> GetDashboardService:
    return GetDashboardService(
        FindProjectRepository(session),
        ListWorkItemsRepository(session),
        ListEvidencesRepository(session),
    )


@router.get(
    "/projects/{project_id}/dashboard",
    response_model=DashboardSchema,
    status_code=status.HTTP_200_OK,
)
async def get_dashboard(
    project_id: str,
    principal: TenantPrincipalSchema = Depends(require_any_project_permission(*DASHBOARD_VIEW_PERMISSIONS)),
    session: AsyncSession = Depends(get_session),
) -> DashboardSchema:
    return await build_get_dashboard_service(session).execute(principal.tenant_id, project_id)


@router.get(
    "/dashboard",
    response_model=DashboardSchema,
    status_code=status.HTTP_200_OK,
    deprecated=True,
    summary="Panel del primer proyecto activo (usa /projects/{projectId}/dashboard)",
)
async def get_dashboard_of_default_project(
    principal: TenantPrincipalSchema = Depends(require_any_permission(*DASHBOARD_VIEW_PERMISSIONS)),
    session: AsyncSession = Depends(get_session),
) -> DashboardSchema:
    project = await ResolveDefaultProjectService(ListProjectsRepository(session)).execute(principal.tenant_id)
    return await build_get_dashboard_service(session).execute(principal.tenant_id, project.id)
