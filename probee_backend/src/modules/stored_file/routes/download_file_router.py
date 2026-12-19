from datetime import datetime, timezone

import re

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.clients.storage_client import get_storage_client
from src.core.config import settings
from src.core.database import get_session
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.stored_file.repositories.find_stored_file_repository import (
    FindStoredFileRepository,
)
from src.shared.constants.file_constants import IMAGE_KINDS, MEDIA_KINDS
from src.shared.enums.file_kind_enum import FileKind
from src.shared.helpers.files.sign_file_url_helper import verify_file_signature

router = APIRouter(tags=["files"])

INLINE_KINDS = {*IMAGE_KINDS, *MEDIA_KINDS, FileKind.PDF}
RANGE_PATTERN = re.compile(r"^bytes=(\d*)-(\d*)$")


@router.get("/files/{tenant_id}/{file_id}")
async def download_file(
    request: Request,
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
    status_code = 200
    range_headers: dict[str, str] = {}
    # Los videos y audios necesitan rangos para poder avanzar y retroceder en el reproductor.
    byte_range = RANGE_PATTERN.match(request.headers.get("range", "").strip())
    if byte_range and (byte_range.group(1) or byte_range.group(2)):
        total = len(data)
        if byte_range.group(1):
            start = int(byte_range.group(1))
            end = min(int(byte_range.group(2)), total - 1) if byte_range.group(2) else total - 1
        else:
            start = max(total - int(byte_range.group(2)), 0)
            end = total - 1
        if start > end or start >= total:
            return Response(status_code=416, headers={"Content-Range": f"bytes */{total}"})
        data = data[start : end + 1]
        status_code = 206
        range_headers = {"Content-Range": f"bytes {start}-{end}/{total}"}
    return Response(
        content=data,
        status_code=status_code,
        media_type=stored_file.content_type,
        headers={
            **range_headers,
            "Accept-Ranges": "bytes",
            "Content-Disposition": f'{disposition}; filename="{stored_file.filename}"',
            "Cache-Control": "private, max-age=3600",
            "X-Content-Type-Options": "nosniff",
            "Content-Security-Policy": "sandbox",
        },
    )
