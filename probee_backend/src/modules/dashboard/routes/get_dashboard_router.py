from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_roles_guard import require_roles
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
from src.shared.enums.role_enum import Role
from src.shared.schemas.actor_schema import ActorSchema
from src.shared.schemas.dashboard_schema import DashboardSchema

router = APIRouter(tags=["dashboard"])


@router.get(
    "/dashboard",
    response_model=DashboardSchema,
    status_code=status.HTTP_200_OK,
)
async def get_dashboard(
    actor: ActorSchema = Depends(require_roles(*Role)),
    session: AsyncSession = Depends(get_session),
) -> DashboardSchema:
    get_dashboard_service = GetDashboardService(
        FindProjectRepository(session),
        ListWorkItemsRepository(session),
        ListEvidencesRepository(session),
    )

    return await get_dashboard_service.execute()
