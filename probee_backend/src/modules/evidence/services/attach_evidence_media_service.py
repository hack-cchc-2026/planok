from dataclasses import dataclass
from datetime import datetime

from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.evidence.models.evidence_media_model import EvidenceMedia
from src.modules.evidence.models.evidence_model import Evidence
from src.modules.evidence.repositories.add_evidence_media_repository import AddEvidenceMediaRepository
from src.modules.evidence.repositories.find_evidence_by_id_repository import FindEvidenceByIdRepository
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.stored_file.repositories.find_stored_file_repository import FindStoredFileRepository
from src.shared.constants.file_constants import (
    MAX_MEDIA_PER_EVIDENCE,
    MEDIA_KINDS,
    UNSUPPORTED_EVIDENCE_MEDIA_MESSAGE,
    VIDEO_KINDS,
)
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.file_category_enum import FileCategory
from src.shared.enums.file_kind_enum import FileKind
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.helpers.files.resolve_photo_urls_helper import FILE_URL_PREFIX
from src.shared.helpers.project.ensure_project_accepts_evidence_helper import ensure_project_accepts_evidence
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


@dataclass
class MediaAttachment:
    """Un archivo por adjuntar y, si la persona la entrega, su ubicación y fecha (mandan sobre las del archivo)."""

    file_id: str
    lat: float | None = None
    lon: float | None = None
    captured_at: datetime | None = None


def _metadata_moment(value: object) -> datetime | None:
    try:
        return datetime.fromisoformat(str(value)) if value else None
    except ValueError:
        return None


class AttachEvidenceMediaService:
    """Agrega videos o audios ya guardados a una evidencia pendiente.

    Solo lo hace quien registró la evidencia o quien puede revisar. Los archivos deben ser de la misma organización.
    La evidencia se busca dentro del proyecto elegido, y un proyecto archivado no recibe archivos.
    """

    def __init__(
        self,
        find_evidence_by_id_repository: FindEvidenceByIdRepository,
        find_project_repository: FindProjectRepository,
        find_stored_file_repository: FindStoredFileRepository,
        add_evidence_media_repository: AddEvidenceMediaRepository,
    ):
        self.find_evidence_by_id_repository = find_evidence_by_id_repository
        self.find_project_repository = find_project_repository
        self.find_stored_file_repository = find_stored_file_repository
        self.add_evidence_media_repository = add_evidence_media_repository

    async def execute(
        self,
        actor: TenantPrincipalSchema,
        project_id: str,
        evidence_id: str,
        attachments: list[MediaAttachment],
        now: datetime,
    ) -> Evidence:
        project = await self.find_project_repository.execute(actor.tenant_id, project_id)
        if project is None:
            raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)
        ensure_project_accepts_evidence(project.status)

        evidence = await self.find_evidence_by_id_repository.execute(actor.tenant_id, project_id, evidence_id)
        if evidence is None:
            raise NotFoundException("No se encontró la evidencia")
        if evidence.status != EvidenceStatus.PENDING.value:
            raise ConflictException("Solo se pueden agregar videos o audios a una evidencia pendiente de revisión")
        if evidence.auditor != actor.name and not actor.has_permission(Module.REVIEW, PermissionAction.APPROVE):
            raise ForbiddenException("Solo quien registró la evidencia o quien puede revisar puede agregarle archivos")
        if not attachments:
            raise BadRequestException("Indica al menos un video o audio", "media")
        unique = list({attachment.file_id: attachment for attachment in attachments}.values())
        if len(evidence.media) + len(unique) > MAX_MEDIA_PER_EVIDENCE:
            raise BadRequestException(f"Una evidencia admite hasta {MAX_MEDIA_PER_EVIDENCE} videos o audios", "media")

        attached_hashes = {item.sha256 for item in evidence.media}
        items: list[EvidenceMedia] = []
        for position, attachment in enumerate(unique, start=len(evidence.media)):
            stored_file = await self.find_stored_file_repository.execute(actor.tenant_id, attachment.file_id)
            if (
                stored_file is None
                or stored_file.category != FileCategory.EVIDENCE_MEDIA.value
                or FileKind(stored_file.kind) not in MEDIA_KINDS
            ):
                raise BadRequestException(UNSUPPORTED_EVIDENCE_MEDIA_MESSAGE, "media")
            if stored_file.sha256 in attached_hashes:
                raise BadRequestException(f"«{stored_file.filename}» ya está adjunto a esta evidencia", "media")
            attached_hashes.add(stored_file.sha256)
            file_metadata = (stored_file.summary or {}).get("metadata") or {}
            has_input_position = attachment.lat is not None and attachment.lon is not None
            use_file_position = not has_input_position and "lat" in file_metadata and "lon" in file_metadata
            items.append(
                EvidenceMedia(
                    tenant_id=actor.tenant_id,
                    project_id=project_id,
                    evidence_id=evidence.id,
                    position=position,
                    url=f"{FILE_URL_PREFIX}{stored_file.id}",
                    media_type="video" if FileKind(stored_file.kind) in VIDEO_KINDS else "audio",
                    kind=stored_file.kind,
                    filename=stored_file.filename,
                    size_bytes=stored_file.size_bytes,
                    sha256=stored_file.sha256,
                    added_by=actor.name,
                    added_at=now,
                    lat=file_metadata["lat"] if use_file_position else attachment.lat,
                    lon=file_metadata["lon"] if use_file_position else attachment.lon,
                    captured_at=attachment.captured_at or _metadata_moment(file_metadata.get("capturedAt")),
                )
            )
        return await self.add_evidence_media_repository.execute(evidence, items)
