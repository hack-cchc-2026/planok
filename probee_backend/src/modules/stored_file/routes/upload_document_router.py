from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.clients.storage_client import get_storage_client
from src.core.database import get_session
from src.core.guards.require_permission_guard import require_permission
from src.modules.stored_file.repositories.save_stored_file_repository import (
    SaveStoredFileRepository,
)
from src.modules.stored_file.services.store_file_service import StoreFileService
from src.shared.constants.file_constants import DOCUMENT_KINDS, MAX_DOCUMENT_BYTES
from src.shared.enums.file_category_enum import FileCategory
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.helpers.files.build_stored_file_schema_helper import build_stored_file_schema
from src.shared.schemas.stored_file_schemas import StoredFileSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["documents"])


@router.post("/documents", response_model=StoredFileSchema, status_code=status.HTTP_201_CREATED)
async def upload_document(
    file: UploadFile = File(...),
    description: str = Form(default="", max_length=300),
    principal: TenantPrincipalSchema = Depends(require_permission(Module.PLAN, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> StoredFileSchema:
    now = datetime.now(timezone.utc)
    data = await file.read(MAX_DOCUMENT_BYTES + 1)
    stored_file = await StoreFileService(SaveStoredFileRepository(session), get_storage_client()).execute(
        principal,
        FileCategory.DOCUMENT,
        data,
        file.filename,
        description,
        DOCUMENT_KINDS,
        MAX_DOCUMENT_BYTES,
        now,
    )
    return build_stored_file_schema(stored_file, now)
