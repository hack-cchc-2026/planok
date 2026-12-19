from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.clients.storage_client import get_storage_client
from src.core.config import settings
from src.core.database import get_session
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.stored_file.repositories.find_stored_file_repository import (
    FindStoredFileRepository,
)
from src.shared.constants.file_constants import IMAGE_KINDS
from src.shared.enums.file_kind_enum import FileKind
from src.shared.helpers.files.sign_file_url_helper import verify_file_signature

router = APIRouter(tags=["files"])

INLINE_KINDS = {*IMAGE_KINDS, FileKind.PDF}


@router.get("/files/{tenant_id}/{file_id}")
async def download_file(
    tenant_id: str,
    file_id: str,
    expires_at: int = Query(alias="exp"),
    signature: str = Query(alias="sig", min_length=64, max_length=64),
    session: AsyncSession = Depends(get_session),
) -> Response:
    now_timestamp = int(datetime.now(timezone.utc).timestamp())
    if not verify_file_signature(settings.jwt_secret, tenant_id, file_id, expires_at, signature, now_timestamp):
        raise NotFoundException("El enlace del archivo venció o no es válido")

    stored_file = await FindStoredFileRepository(session).execute(tenant_id, file_id)
    if stored_file is None:
        raise NotFoundException("No se encontró el archivo")

    data = await get_storage_client().load(stored_file.storage_key)
    disposition = "inline" if FileKind(stored_file.kind) in INLINE_KINDS else "attachment"
    return Response(
        content=data,
        media_type=stored_file.content_type,
        headers={
            "Content-Disposition": f'{disposition}; filename="{stored_file.filename}"',
            "Cache-Control": "private, max-age=3600",
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": "sandbox",
        },
    )
