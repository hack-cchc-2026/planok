from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_permission_guard import require_permission
from src.modules.project.repositories.save_project_repository import SaveProjectRepository
from src.modules.project.services.create_project_service import CreateProjectService
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.helpers.evidence.get_utc_now_helper import get_utc_now
from src.shared.schemas.project_command_schemas import CreateProjectSchema
from src.shared.schemas.project_schema import ProjectSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.shared.helpers.project.hide_contract_amounts_helper import contract_for

router = APIRouter(tags=["project"])


@router.post(
    "/projects",
    response_model=ProjectSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_project(
    request: CreateProjectSchema,
    principal: TenantPrincipalSchema = Depends(require_permission(Module.PLAN, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> ProjectSchema:
    project = await CreateProjectService(SaveProjectRepository(session)).execute(principal, request, get_utc_now())
    return contract_for(project, principal)
