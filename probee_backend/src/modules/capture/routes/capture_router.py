"""Rutas públicas del enlace de captura. No piden sesión: el token de un solo uso es la credencial.

El token llega en el encabezado Authorization ("Capture <token>"), nunca en la URL, para que no quede
en los registros de acceso.
"""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, Form, Header, Request, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import settings
from src.core.database import get_session
from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.activity.services.record_activity_service import record_activity
from src.modules.capture.services.capture_service import (
    INVALID_LINK_MESSAGE,
    CapturedVideo,
    CaptureService,
)
from src.shared.constants.file_constants import MAX_VIDEO_BYTES
from src.shared.enums.activity_channel_enum import ActivityChannel
from src.shared.enums.module_enum import Module
from src.shared.helpers.evidence.parse_photos_meta_helper import parse_photos_meta
from src.shared.schemas.activity_schemas import ActivityEntrySchema
from src.shared.schemas.uploaded_photo_schema import UploadedPhotoSchema

router = APIRouter(tags=["capture"])

TOKEN_SCHEME = "capture "


def _token(authorization: str | None) -> str:
    if not authorization or not authorization.lower().startswith(TOKEN_SCHEME):
        raise NotFoundException(INVALID_LINK_MESSAGE)
    return authorization[len(TOKEN_SCHEME):].strip()


@router.get("/capture", status_code=status.HTTP_200_OK)
async def describe_capture(
    request: Request,
    authorization: str | None = Header(default=None),
    session: AsyncSession = Depends(get_session),
) -> dict:
    service = CaptureService(session, request.app.state.storage_client)
    return await service.describe(_token(authorization), datetime.now(timezone.utc))


@router.post("/capture", status_code=status.HTTP_201_CREATED)
async def submit_capture(
    request: Request,
    photos_meta: str = Form(alias="photosMeta"),
    photos: list[UploadFile] = File(),
    videos_meta: str = Form(default="[]", alias="videosMeta"),
    videos: list[UploadFile] = File(default=[]),
    authorization: str | None = Header(default=None),
    session: AsyncSession = Depends(get_session),
) -> dict:
    now = datetime.now(timezone.utc)
    token = _token(authorization)
    parsed_photos_meta = parse_photos_meta(photos_meta)
    if len(parsed_photos_meta) != len(photos):
        raise BadRequestException("Los datos de las fotos no coinciden con las fotos", "photosMeta")
    parsed_videos_meta = parse_photos_meta(videos_meta) if videos else []
    if len(parsed_videos_meta) != len(videos):
        raise BadRequestException("Los datos de los videos no coinciden con los videos", "videosMeta")

    uploaded_photos = [
        UploadedPhotoSchema(content=await photo.read(settings.max_photo_bytes + 1), meta=meta)
        for photo, meta in zip(photos, parsed_photos_meta, strict=True)
    ]
    captured_videos = [
        CapturedVideo(
            content=await video.read(MAX_VIDEO_BYTES + 1),
            filename=video.filename,
            lat=meta.lat,
            lon=meta.lon,
            captured_at=meta.captured_at,
        )
        for video, meta in zip(videos, parsed_videos_meta, strict=True)
    ]

    service = CaptureService(session, request.app.state.storage_client)
    capture, principal, evidence = await service.submit(token, uploaded_photos, captured_videos, now)
    has_location = any(photo.lat is not None for photo in evidence.photos)
    await record_activity(
        ActivityEntrySchema(
            tenant_id=principal.tenant_id,
            user_id=principal.user_id,
            user_name=principal.name,
            user_email=principal.email,
            channel=ActivityChannel(capture.channel),
            action="capture.submit",
            module=Module.EVIDENCE.value,
            summary=f"Registró la evidencia {evidence.id} con el enlace de captura",
            details={
                "captureId": capture.id,
                "evidenceId": evidence.id,
                "workItemId": evidence.work_item_id,
                "photos": len(uploaded_photos),
                "videos": len(captured_videos),
                "deviceLocation": has_location,
            },
        )
    )
    return {
        "evidenceId": evidence.id,
        "workItemId": evidence.work_item_id,
        "flags": [flag.value for flag in evidence.flags],
        "hasLocation": has_location,
    }
