from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission_by_query
from src.modules.stored_file.repositories.list_stored_files_repository import (
    ListStoredFilesRepository,
)
from src.shared.enums.file_category_enum import FileCategory
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.helpers.files.build_stored_file_schema_helper import build_stored_file_schema
from src.shared.schemas.stored_file_schemas import StoredFileSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["documents"])


@router.get("/documents", response_model=list[StoredFileSchema], status_code=status.HTTP_200_OK)
async def list_documents(
    # Con projectId, solo los documentos de ese proyecto; sin él, todos los de la organización.
    project_id: str | None = Query(default=None, alias="projectId", max_length=50),
    principal: TenantPrincipalSchema = Depends(require_project_permission_by_query(Module.PLAN, PermissionAction.READ)),
    session: AsyncSession = Depends(get_session),
) -> list[StoredFileSchema]:
    now = datetime.now(timezone.utc)
    files = await ListStoredFilesRepository(session).execute(principal.tenant_id, FileCategory.DOCUMENT.value, project_id)
    return [build_stored_file_schema(stored_file, now) for stored_file in files]
