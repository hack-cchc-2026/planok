from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.modules.evidence.repositories.list_evidences_repository import ListEvidencesRepository
from src.modules.payment.repositories.list_payment_statements_repository import ListPaymentStatementsRepository
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.project.repositories.save_project_repository import SaveProjectRepository
from src.modules.project.services.update_project_service import UpdateProjectService
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.project_command_schemas import UpdateProjectSchema
from src.shared.schemas.project_schema import ProjectSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.shared.helpers.project.hide_contract_amounts_helper import contract_for

router = APIRouter(tags=["project"])


# Pasar el proyecto a activo exige además plan:approve (lo revisa el servicio).
@router.patch(
    "/projects/{project_id}",
    response_model=ProjectSchema,
    status_code=status.HTTP_200_OK,
)
async def update_project(
    project_id: str,
    request: UpdateProjectSchema,
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.PLAN, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> ProjectSchema:
    project = await UpdateProjectService(
        FindProjectRepository(session),
        SaveProjectRepository(session),
        ListPaymentStatementsRepository(session),
        ListEvidencesRepository(session),
    ).execute(principal, project_id, request)
    return contract_for(project, principal)
