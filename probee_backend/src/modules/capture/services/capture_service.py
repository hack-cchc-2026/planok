"""Enlaces de captura: el agente prepara la evidencia y la persona la completa con su teléfono.

Flujo:
1. El agente llama a request_capture_link con la partida, el resultado, los criterios y el comentario.
2. La persona abre el enlace en su teléfono (no necesita iniciar sesión), toma la foto o el video y envía.
   El navegador entrega la ubicación del dispositivo: no la escribe nadie ni pasa por el agente.
3. El servidor registra la evidencia a nombre de quien pidió el enlace, con sus permisos vigentes.
"""

import hashlib
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import uuid4

from src.core.clients.storage_client import StorageClient
from src.core.config import settings
from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.capture.models.capture_request_model import CaptureRequest
from src.modules.capture.repositories.capture_request_repository import CaptureRequestRepository
from src.modules.evidence.repositories.add_evidence_media_repository import AddEvidenceMediaRepository
from src.modules.evidence.repositories.create_evidence_repository import CreateEvidenceRepository
from src.modules.evidence.repositories.find_evidence_by_id_repository import FindEvidenceByIdRepository
from src.modules.evidence.repositories.list_photos_repository import ListPhotosRepository
from src.modules.evidence.services.attach_evidence_media_service import (
    AttachEvidenceMediaService,
    MediaAttachment,
)
from src.modules.evidence.services.create_evidence_service import CreateEvidenceService
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.project.repositories.find_work_item_by_id_repository import FindWorkItemByIdRepository
from src.modules.stored_file.repositories.find_stored_file_repository import FindStoredFileRepository
from src.modules.stored_file.repositories.save_stored_file_repository import SaveStoredFileRepository
from src.modules.stored_file.services.store_file_service import StoreFileService
from src.modules.tenant_user.repositories.find_tenant_user_repository import FindTenantUserRepository
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.constants.evidence_constants import MAX_COMMENT_LENGTH
from src.shared.constants.file_constants import (
    MAX_AUDIO_BYTES,
    MAX_MEDIA_PER_EVIDENCE,
    MAX_VIDEO_BYTES,
    MEDIA_KINDS,
    UNSUPPORTED_EVIDENCE_MEDIA_MESSAGE,
    VIDEO_KINDS,
)
from src.shared.enums.file_category_enum import FileCategory
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.enums.result_enum import Result
from src.shared.helpers.files.detect_file_kind_helper import detect_file_kind
from src.shared.helpers.payment.resolve_evidence_progress_helper import resolve_evidence_progress
from src.shared.helpers.project.ensure_project_accepts_evidence_helper import ensure_project_accepts_evidence
from src.shared.helpers.tenant_user.build_tenant_principal_helper import build_tenant_principal
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.evidence_upload_schema import EvidenceUploadSchema
from src.shared.schemas.photo_meta_schema import PhotoMetaSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.shared.schemas.uploaded_photo_schema import UploadedPhotoSchema
from src.shared.schemas.work_item_schema import WorkItemSchema
from src.shared.services.storage.save_photo_service import SavePhotoService

CAPTURE_LINK_MINUTES = 30
CAPTURE_PAGE_PATH = "/capturar"
INVALID_LINK_MESSAGE = "El enlace de captura no es válido o ya venció. Pide uno nuevo al asistente"
USED_LINK_MESSAGE = "Este enlace ya se usó para registrar una evidencia"


def hash_capture_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def capture_url(token: str) -> str:
    # El token va en el fragmento (#): el navegador no lo envía al servidor, así no queda en logs ni proxies.
    return f"{settings.public_base}{CAPTURE_PAGE_PATH}#t={token}"


@dataclass
class CapturedVideo:
    content: bytes
    filename: str | None
    lat: float | None
    lon: float | None
    captured_at: datetime | None


def _capture_status(capture: CaptureRequest, now: datetime) -> str:
    if capture.evidence_id:
        return "completed"
    if capture.used_at is not None:
        return "processing"
    if capture.expires_at <= now:
        return "expired"
    return "pending"


class CaptureService:
    def __init__(self, session, storage: StorageClient):
        self.session = session
        self.storage = storage
        self.captures = CaptureRequestRepository(session)

    async def _work_item(self, tenant_id: str, project_id: str, work_item_id: str) -> WorkItemSchema:
        model = await FindWorkItemByIdRepository(self.session).execute(tenant_id, project_id, work_item_id)
        if model is None:
            raise BadRequestException(f"La partida {work_item_id} no existe", "workItemId")
        return WorkItemSchema.model_validate(model)

    async def create(
        self,
        principal: TenantPrincipalSchema,
        channel: str,
        project_id: str,
        work_item_id: str,
        result: Result,
        criteria_met: list[str],
        comment: str,
        now: datetime,
        progress_pct: float | None = None,
        media_file_ids: list[str] | None = None,
    ) -> tuple[CaptureRequest, str]:
        if not principal.can_see_project(project_id):
            raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)
        principal = principal.for_project(project_id)
        if not principal.has_permission(Module.EVIDENCE, PermissionAction.WRITE):
            raise ForbiddenException("No tienes permiso para registrar evidencias")
        project = await FindProjectRepository(self.session).execute(principal.tenant_id, project_id)
        if project is None:
            raise NotFoundException(f"No existe el proyecto {project_id}")
        # Se valida al crear el enlace para no mandar a la obra a alguien con un enlace que no servirá.
        ensure_project_accepts_evidence(project.status)
        progress_pct = resolve_evidence_progress(getattr(project, "payment_mode", None), progress_pct)
        work_item = await self._work_item(principal.tenant_id, project_id, work_item_id)
        unknown = [criterion for criterion in criteria_met if criterion not in work_item.criteria]
        if unknown:
            raise BadRequestException("Hay criterios que no pertenecen a la partida", "criteriaMet")
        if len(comment.strip()) > MAX_COMMENT_LENGTH:
            raise BadRequestException(f"El comentario puede tener hasta {MAX_COMMENT_LENGTH} caracteres", "comment")
        media_ids = list(dict.fromkeys(media_file_ids or []))
        if len(media_ids) > MAX_MEDIA_PER_EVIDENCE:
            raise BadRequestException(f"Puedes adjuntar hasta {MAX_MEDIA_PER_EVIDENCE} videos o audios", "mediaFileIds")
        for file_id in media_ids:
            stored = await FindStoredFileRepository(self.session).execute(principal.tenant_id, file_id)
            if stored is None or stored.category != FileCategory.EVIDENCE_MEDIA.value:
                raise BadRequestException(f"No se encontró el video o audio {file_id}. Usa el fileId que devuelve upload_media", "mediaFileIds")
        token = secrets.token_urlsafe(32)
        capture = await self.captures.save(
            CaptureRequest(
                id=str(uuid4()),
                tenant_id=principal.tenant_id,
                user_id=principal.user_id,
                token_hash=hash_capture_token(token),
                channel=channel,
                project_id=project_id,
                work_item_id=work_item.id,
                result=result.value,
                criteria_met=list(dict.fromkeys(criteria_met)),
                comment=comment.strip(),
                progress_pct=progress_pct,
                media_file_ids=media_ids,
                created_at=now,
                expires_at=now + timedelta(minutes=CAPTURE_LINK_MINUTES),
            )
        )
        return capture, token

    async def status(self, principal: TenantPrincipalSchema, capture_id: str, now: datetime) -> dict:
        capture = await self.captures.find(principal.tenant_id, principal.user_id, capture_id)
        if capture is None:
            raise NotFoundException("No se encontró ese enlace de captura")
        data: dict = {
            "captureId": capture.id,
            "projectId": capture.project_id,
            "workItemId": capture.work_item_id,
            "status": _capture_status(capture, now),
        }
        if capture.evidence_id:
            evidence = await FindEvidenceByIdRepository(self.session).execute(capture.tenant_id, capture.project_id, capture.evidence_id)
            if evidence is not None:
                data["evidence"] = {
                    "id": evidence.id,
                    "status": evidence.status,
                    "flags": evidence.flags,
                    "photoCount": len(evidence.photos),
                    "mediaCount": len(evidence.media),
                    "hasLocation": any(photo.lat is not None for photo in evidence.photos),
                }
        return data

    async def _resolve(self, token: str, now: datetime) -> tuple[CaptureRequest, TenantPrincipalSchema]:
        capture = await self.captures.find_by_token_hash(hash_capture_token(token)) if token else None
        if capture is None or capture.expires_at <= now:
            raise NotFoundException(INVALID_LINK_MESSAGE)
        user = await FindTenantUserRepository(self.session).execute(capture.tenant_id, capture.user_id)
        if user is None or not user.is_active or not user.tenant.is_active:
            raise NotFoundException(INVALID_LINK_MESSAGE)
        principal = build_tenant_principal(user)
        # Los permisos (de la organización y del proyecto del enlace) se vuelven a revisar al usarlo: si se
        # los quitaron, ya no sirve.
        if not principal.can_see_project(capture.project_id):
            raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)
        principal = principal.for_project(capture.project_id)
        if not principal.has_permission(Module.EVIDENCE, PermissionAction.WRITE):
            raise ForbiddenException("Ya no tienes permiso para registrar evidencias")
        return capture, principal

    async def describe(self, token: str, now: datetime) -> dict:
        capture, principal = await self._resolve(token, now)
        work_item = await self._work_item(capture.tenant_id, capture.project_id, capture.work_item_id)
        project = await FindProjectRepository(self.session).execute(capture.tenant_id, capture.project_id)
        return {
            "status": _capture_status(capture, now),
            "organization": principal.tenant_name,
            "project": {"id": capture.project_id, "name": project.name if project else capture.project_id},
            "userName": principal.name,
            # Todos los criterios de la partida, con el origen de los que vienen de una especialidad, para mostrar
            # en el teléfono cuáles se marcaron como cumplidos.
            "workItem": {
                "id": work_item.id,
                "name": work_item.name,
                "criteria": work_item.criteria,
                "criteriaSources": work_item.criteria_sources,
            },
            "result": capture.result,
            "criteriaMet": capture.criteria_met,
            "comment": capture.comment,
            "expiresAt": capture.expires_at.isoformat(),
            "evidenceId": capture.evidence_id,
            "maxVideos": max(MAX_MEDIA_PER_EVIDENCE - len(capture.media_file_ids or []), 0),
            "preloadedMedia": len(capture.media_file_ids or []),
        }

    async def submit(
        self,
        token: str,
        photos: list[UploadedPhotoSchema],
        videos: list[CapturedVideo],
        now: datetime,
    ) -> tuple[CaptureRequest, TenantPrincipalSchema, EvidenceSchema]:
        capture, principal = await self._resolve(token, now)
        if capture.used_at is not None:
            raise BadRequestException(USED_LINK_MESSAGE, "token")
        preloaded = list(capture.media_file_ids or [])
        if len(videos) + len(preloaded) > MAX_MEDIA_PER_EVIDENCE:
            raise BadRequestException(f"Puedes adjuntar hasta {MAX_MEDIA_PER_EVIDENCE} videos", "videos")
        for video in videos:
            kind = detect_file_kind(video.content)
            if kind not in MEDIA_KINDS:
                raise BadRequestException(UNSUPPORTED_EVIDENCE_MEDIA_MESSAGE, "videos")
            if len(video.content) > (MAX_VIDEO_BYTES if kind in VIDEO_KINDS else MAX_AUDIO_BYTES):
                raise BadRequestException("El video es demasiado grande", "videos")
        if not await self.captures.claim(capture.id, now):
            raise BadRequestException(USED_LINK_MESSAGE, "token")
        try:
            evidence = await CreateEvidenceService(
                FindWorkItemByIdRepository(self.session),
                FindProjectRepository(self.session),
                ListPhotosRepository(self.session),
                CreateEvidenceRepository(self.session),
                SavePhotoService(self.storage),
            ).execute(
                principal,
                capture.project_id,
                EvidenceUploadSchema(
                    work_item_id=capture.work_item_id,
                    result=Result(capture.result),
                    criteria_met=list(capture.criteria_met),
                    comment=capture.comment,
                    photos=photos,
                    progress_pct=capture.progress_pct,
                ),
            )
        except Exception:
            # La evidencia no se creó: el enlace se puede volver a usar.
            await self.session.rollback()
            await self.captures.release(capture.id)
            raise
        await self.captures.set_evidence(capture.id, evidence.id)

        attachments = [MediaAttachment(file_id) for file_id in preloaded]
        if videos:
            store = StoreFileService(SaveStoredFileRepository(self.session), self.storage)
            for video in videos:
                kind = detect_file_kind(video.content)
                stored = await store.execute(
                    principal,
                    FileCategory.EVIDENCE_MEDIA,
                    video.content,
                    video.filename,
                    "Capturado con el enlace de Probee",
                    MEDIA_KINDS,
                    MAX_VIDEO_BYTES if kind in VIDEO_KINDS else MAX_AUDIO_BYTES,
                    now,
                    unsupported_message=UNSUPPORTED_EVIDENCE_MEDIA_MESSAGE,
                    project_id=capture.project_id,
                )
                attachments.append(MediaAttachment(stored.id, video.lat, video.lon, video.captured_at))
        if attachments:
            await AttachEvidenceMediaService(
                FindEvidenceByIdRepository(self.session),
                FindProjectRepository(self.session),
                FindStoredFileRepository(self.session),
                AddEvidenceMediaRepository(self.session),
            ).execute(principal, capture.project_id, evidence.id, attachments, now)
        return capture, principal, evidence


def build_photo_meta(hash_value: str, lat: float | None, lon: float | None, captured_at: datetime) -> PhotoMetaSchema:
    return PhotoMetaSchema(hash=hash_value, lat=lat, lon=lon, captured_at=captured_at)
