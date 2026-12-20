from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.clients.storage_client import get_storage_client
from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.project_import.repositories.count_project_evidences_repository import CountProjectEvidencesRepository
from src.modules.project_import.repositories.list_project_documents_repository import ListProjectDocumentsRepository
from src.modules.project_import.repositories.replace_project_plan_repository import ReplaceProjectPlanRepository
from src.modules.project_import.services.apply_import_service import ApplyImportService
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.import_proposal_schemas import ApplyImportSchema
from src.shared.schemas.project_schema import ProjectSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.shared.helpers.project.hide_contract_amounts_helper import contract_for

router = APIRouter(tags=["project-import"])


# Guarda la propuesta revisada; el proyecto sigue en borrador (activarlo exige plan:approve aparte).
@router.post(
    "/projects/{project_id}/imports/apply",
    response_model=ProjectSchema,
    status_code=status.HTTP_200_OK,
)
async def apply_import(
    project_id: str,
    request: ApplyImportSchema,
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.PLAN, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> ProjectSchema:
    project = await ApplyImportService(
        FindProjectRepository(session),
        CountProjectEvidencesRepository(session),
        ListProjectDocumentsRepository(session),
        ReplaceProjectPlanRepository(session),
        get_storage_client(),
    ).execute(principal, project_id, request, datetime.now(timezone.utc))
    return contract_for(project, principal)
