from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.get_current_platform_admin_guard import get_current_platform_admin
from src.modules.project.repositories.list_projects_repository import ListProjectsRepository
from src.shared.enums.project_status_enum import ProjectStatus
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema
from src.shared.schemas.project_option_schema import ProjectOptionSchema

router = APIRouter(tags=["platform"])


@router.get(
    "/platform/tenants/{tenant_id}/projects",
    response_model=list[ProjectOptionSchema],
    status_code=status.HTTP_200_OK,
)
async def platform_list_tenant_projects(
    tenant_id: str,
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
    session: AsyncSession = Depends(get_session),
) -> list[ProjectOptionSchema]:
    """Proyectos de una organización, para dar permisos por proyecto desde el backoffice."""
    projects = await ListProjectsRepository(session).execute(tenant_id)
    return [ProjectOptionSchema(id=project.id, name=project.name, status=ProjectStatus(project.status)) for project in projects]
