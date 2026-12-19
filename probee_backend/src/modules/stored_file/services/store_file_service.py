import asyncio
import hashlib
from collections.abc import Collection
from datetime import datetime
from uuid import uuid4

from src.core.clients.storage_client import StorageClient
from src.core.exceptions.bad_request_exception import BadRequestException
from src.modules.stored_file.models.stored_file_model import StoredFile
from src.modules.stored_file.repositories.save_stored_file_repository import (
    SaveStoredFileRepository,
)
from src.shared.constants.file_constants import (
    CONTENT_TYPES,
    FILE_TOO_LARGE_MESSAGE,
    MAX_DESCRIPTION_LENGTH,
    UNSUPPORTED_FILE_MESSAGE,
)
from src.shared.enums.file_category_enum import FileCategory
from src.shared.enums.file_kind_enum import FileKind
from src.shared.helpers.files.detect_file_kind_helper import detect_file_kind
from src.shared.helpers.files.sanitize_filename_helper import sanitize_filename
from src.shared.helpers.files.summarize_file_helper import summarize_file
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


class StoreFileService:
    def __init__(self, save_stored_file_repository: SaveStoredFileRepository, storage: StorageClient):
        self.save_stored_file_repository = save_stored_file_repository
        self.storage = storage

    async def execute(
        self,
        principal: TenantPrincipalSchema,
        category: FileCategory,
        data: bytes,
        filename: str | None,
        description: str,
        allowed_kinds: Collection[FileKind],
        max_bytes: int,
        now: datetime,
        unsupported_message: str = UNSUPPORTED_FILE_MESSAGE,
        project_id: str | None = None,
    ) -> StoredFile:
        if not data:
            raise BadRequestException("El archivo está vacío", "file")
        if len(data) > max_bytes:
            raise BadRequestException(FILE_TOO_LARGE_MESSAGE, "file")

        kind = detect_file_kind(data)
        if kind is None or kind not in allowed_kinds:
            raise BadRequestException(unsupported_message, "file")

        file_id = str(uuid4())
        storage_key = f"tenants/{principal.tenant_id}/{category.value}/{file_id}"
        summary = await asyncio.to_thread(summarize_file, kind, data)
        await self.storage.save(storage_key, data, CONTENT_TYPES[kind])

        return await self.save_stored_file_repository.execute(
            StoredFile(
                id=file_id,
                tenant_id=principal.tenant_id,
                project_id=project_id,
                category=category.value,
                kind=kind.value,
                filename=sanitize_filename(filename, f"archivo.{kind.value}"),
                content_type=CONTENT_TYPES[kind],
                size_bytes=len(data),
                sha256=hashlib.sha256(data).hexdigest(),
                storage_key=storage_key,
                description=description.strip()[:MAX_DESCRIPTION_LENGTH],
                summary=summary,
                uploaded_by_id=principal.user_id,
                uploaded_by_name=principal.name,
                created_at=now,
            )
        )
