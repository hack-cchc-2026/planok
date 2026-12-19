from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_permission_guard import require_permission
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
    principal: TenantPrincipalSchema = Depends(require_permission(Module.PLAN, PermissionAction.READ)),
    session: AsyncSession = Depends(get_session),
) -> list[StoredFileSchema]:
    now = datetime.now(timezone.utc)
    files = await ListStoredFilesRepository(session).execute(principal.tenant_id, FileCategory.DOCUMENT.value)
    return [build_stored_file_schema(stored_file, now) for stored_file in files]
