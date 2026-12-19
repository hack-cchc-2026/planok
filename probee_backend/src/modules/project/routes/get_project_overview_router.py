from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_permission_guard import require_any_permission
from src.modules.project.repositories.find_project_repository import (
    FindProjectRepository,
)
from src.modules.project.repositories.list_work_items_repository import (
    ListWorkItemsRepository,
)
from src.modules.project.repositories.list_zones_repository import ListZonesRepository
from src.modules.project.services.get_project_overview_service import (
    GetProjectOverviewService,
)
from src.shared.constants.permission_group_constants import PROJECT_VIEW_PERMISSIONS
from src.shared.schemas.project_overview_schema import ProjectOverviewSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["project"])


@router.get(
    "/projects/current",
    response_model=ProjectOverviewSchema,
    status_code=status.HTTP_200_OK,
)
async def get_project_overview(
    principal: TenantPrincipalSchema = Depends(require_any_permission(*PROJECT_VIEW_PERMISSIONS)),
    session: AsyncSession = Depends(get_session),
) -> ProjectOverviewSchema:
    get_project_overview_service = GetProjectOverviewService(
        FindProjectRepository(session),
        ListZonesRepository(session),
        ListWorkItemsRepository(session),
    )
    return await get_project_overview_service.execute(principal.tenant_id)
