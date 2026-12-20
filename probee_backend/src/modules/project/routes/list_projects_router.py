from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_any_permission_in_some_project
from src.modules.evidence.repositories.list_evidences_repository import ListEvidencesRepository
from src.modules.project.repositories.list_projects_repository import ListProjectsRepository
from src.modules.project.repositories.list_work_items_repository import ListWorkItemsRepository
from src.modules.project.services.list_projects_service import ListProjectsService
from src.shared.constants.permission_group_constants import PROJECT_VIEW_PERMISSIONS
from src.shared.schemas.project_summary_schema import ProjectSummarySchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["project"])


@router.get(
    "/projects",
    response_model=list[ProjectSummarySchema],
    status_code=status.HTTP_200_OK,
)
async def list_projects(
    principal: TenantPrincipalSchema = Depends(require_any_permission_in_some_project(*PROJECT_VIEW_PERMISSIONS)),
    session: AsyncSession = Depends(get_session),
) -> list[ProjectSummarySchema]:
    return await ListProjectsService(
        ListProjectsRepository(session),
        ListWorkItemsRepository(session),
        ListEvidencesRepository(session),
    ).execute(principal.tenant_id, visible_project_ids=principal.visible_project_ids())
