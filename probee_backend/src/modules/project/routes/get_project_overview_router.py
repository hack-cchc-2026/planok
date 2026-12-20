from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_any_project_permission
from src.core.guards.require_permission_guard import require_any_permission
from src.modules.project.repositories.find_project_repository import (
    FindProjectRepository,
)
from src.modules.project.repositories.list_projects_repository import ListProjectsRepository
from src.modules.project.repositories.list_work_items_repository import (
    ListWorkItemsRepository,
)
from src.modules.project.repositories.list_zones_repository import ListZonesRepository
from src.modules.project.services.get_project_overview_service import (
    GetProjectOverviewService,
)
from src.modules.project.services.resolve_default_project_service import (
    ResolveDefaultProjectService,
)
from src.shared.helpers.project.hide_contract_amounts_helper import can_see_amounts
from src.shared.constants.permission_group_constants import PROJECT_VIEW_PERMISSIONS
from src.shared.schemas.project_overview_schema import ProjectOverviewSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["project"])


def build_get_project_overview_service(session: AsyncSession) -> GetProjectOverviewService:
    return GetProjectOverviewService(
        FindProjectRepository(session),
        ListZonesRepository(session),
        ListWorkItemsRepository(session),
    )


# Debe registrarse antes de /projects/{project_id} para que "current" no se lea como un id.
@router.get(
    "/projects/current",
    response_model=ProjectOverviewSchema,
    status_code=status.HTTP_200_OK,
    deprecated=True,
    summary="Resumen del primer proyecto activo (usa /projects/{projectId})",
)
async def get_current_project_overview(
    principal: TenantPrincipalSchema = Depends(require_any_permission(*PROJECT_VIEW_PERMISSIONS)),
    session: AsyncSession = Depends(get_session),
) -> ProjectOverviewSchema:
    project = await ResolveDefaultProjectService(ListProjectsRepository(session)).execute(principal.tenant_id)
    return await build_get_project_overview_service(session).execute(
        principal.tenant_id, project.id, show_amounts=can_see_amounts(principal)
    )


@router.get(
    "/projects/{project_id}",
    response_model=ProjectOverviewSchema,
    status_code=status.HTTP_200_OK,
)
async def get_project_overview(
    project_id: str,
    principal: TenantPrincipalSchema = Depends(require_any_project_permission(*PROJECT_VIEW_PERMISSIONS)),
    session: AsyncSession = Depends(get_session),
) -> ProjectOverviewSchema:
    return await build_get_project_overview_service(session).execute(
        principal.tenant_id, project_id, show_amounts=can_see_amounts(principal)
    )
