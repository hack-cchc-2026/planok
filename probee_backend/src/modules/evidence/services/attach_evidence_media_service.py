from datetime import datetime

from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.evidence.models.evidence_media_model import EvidenceMedia
from src.modules.evidence.models.evidence_model import Evidence
from src.modules.evidence.repositories.add_evidence_media_repository import AddEvidenceMediaRepository
from src.modules.evidence.repositories.find_evidence_by_id_repository import FindEvidenceByIdRepository
from src.modules.stored_file.repositories.find_stored_file_repository import FindStoredFileRepository
from src.shared.constants.file_constants import (
    MAX_MEDIA_PER_EVIDENCE,
    MEDIA_KINDS,
    UNSUPPORTED_EVIDENCE_MEDIA_MESSAGE,
    VIDEO_KINDS,
)
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.file_category_enum import FileCategory
from src.shared.enums.file_kind_enum import FileKind
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.helpers.files.resolve_photo_urls_helper import FILE_URL_PREFIX
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


class AttachEvidenceMediaService:
    """Agrega videos o audios ya guardados a una evidencia pendiente.

    Solo lo hace quien registró la evidencia o quien puede revisar. Los archivos deben ser de la misma organización.
    """

    def __init__(
        self,
        find_evidence_by_id_repository: FindEvidenceByIdRepository,
        find_stored_file_repository: FindStoredFileRepository,
        add_evidence_media_repository: AddEvidenceMediaRepository,
    ):
        self.find_evidence_by_id_repository = find_evidence_by_id_repository
        self.find_stored_file_repository = find_stored_file_repository
        self.add_evidence_media_repository = add_evidence_media_repository

    async def execute(
        self,
        actor: TenantPrincipalSchema,
        evidence_id: str,
        file_ids: list[str],
        now: datetime,
    ) -> Evidence:
        evidence = await self.find_evidence_by_id_repository.execute(actor.tenant_id, evidence_id)
        if evidence is None:
            raise NotFoundException("No se encontró la evidencia")
        if evidence.status != EvidenceStatus.PENDING.value:
            raise ConflictException("Solo se pueden agregar videos o audios a una evidencia pendiente de revisión")
        if evidence.auditor != actor.name and not actor.has_permission(Module.REVIEW, PermissionAction.APPROVE):
            raise ForbiddenException("Solo quien registró la evidencia o quien puede revisar puede agregarle archivos")
        if not file_ids:
            raise BadRequestException("Indica al menos un video o audio", "media")
        unique_ids = list(dict.fromkeys(file_ids))
        if len(evidence.media) + len(unique_ids) > MAX_MEDIA_PER_EVIDENCE:
            raise BadRequestException(f"Una evidencia admite hasta {MAX_MEDIA_PER_EVIDENCE} videos o audios", "media")

        attached_hashes = {item.sha256 for item in evidence.media}
        items: list[EvidenceMedia] = []
        for position, file_id in enumerate(unique_ids, start=len(evidence.media)):
            stored_file = await self.find_stored_file_repository.execute(actor.tenant_id, file_id)
            if (
                stored_file is None
                or stored_file.category != FileCategory.EVIDENCE_MEDIA.value
                or FileKind(stored_file.kind) not in MEDIA_KINDS
            ):
                raise BadRequestException(UNSUPPORTED_EVIDENCE_MEDIA_MESSAGE, "media")
            if stored_file.sha256 in attached_hashes:
                raise BadRequestException(f"«{stored_file.filename}» ya está adjunto a esta evidencia", "media")
            attached_hashes.add(stored_file.sha256)
            items.append(
                EvidenceMedia(
                    tenant_id=actor.tenant_id,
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
                )
            )
        return await self.add_evidence_media_repository.execute(evidence, items)
