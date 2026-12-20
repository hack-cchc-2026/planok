from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.exceptions.not_found_exception import NotFoundException
from src.core.guards.require_project_permission_guard import require_project_permission
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.project_import.repositories.list_project_documents_repository import ListProjectDocumentsRepository
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.helpers.files.build_stored_file_schema_helper import build_stored_file_schema
from src.shared.schemas.project_document_schema import ProjectDocumentSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["project-import"])


@router.get(
    "/projects/{project_id}/documents",
    response_model=list[ProjectDocumentSchema],
    status_code=status.HTTP_200_OK,
)
async def list_project_documents(
    project_id: str,
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.PLAN, PermissionAction.READ)),
    session: AsyncSession = Depends(get_session),
) -> list[ProjectDocumentSchema]:
    if await FindProjectRepository(session).execute(principal.tenant_id, project_id) is None:
        raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)
    now = datetime.now(timezone.utc)
    rows = await ListProjectDocumentsRepository(session).execute(principal.tenant_id, project_id)
    return [
        ProjectDocumentSchema(**build_stored_file_schema(stored_file, now).model_dump(), doc_type=document.doc_type)
        for document, stored_file in rows
    ]
