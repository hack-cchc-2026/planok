import asyncio
import logging
from uuid import uuid4

from src.core.config import settings
from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.not_found_exception import NotFoundException
from src.core.exceptions.service_unavailable_exception import ServiceUnavailableException
from src.modules.evidence.repositories.create_evidence_repository import (
    CreateEvidenceRepository,
)
from src.modules.evidence.repositories.list_photos_repository import ListPhotosRepository
from src.modules.project.repositories.find_project_repository import (
    FindProjectRepository,
)
from src.modules.project.repositories.find_work_item_by_id_repository import (
    FindWorkItemByIdRepository,
)
from src.shared.constants.evidence_constants import (
    MAX_PHOTOS_PER_EVIDENCE,
    MIN_PHOTOS_PER_EVIDENCE,
)
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.helpers.evidence.analyze_photo_upload_helper import analyze_photo_upload
from src.shared.helpers.evidence.get_utc_now_helper import get_utc_now
from src.shared.helpers.payment.resolve_evidence_progress_helper import resolve_evidence_progress
from src.shared.helpers.project.build_project_schema_helper import build_project_schema
from src.shared.helpers.project.ensure_project_accepts_evidence_helper import ensure_project_accepts_evidence
from src.shared.helpers.rules.calculate_evidence_flags_helper import (
    calculate_evidence_flags,
)
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.evidence_upload_schema import EvidenceUploadSchema
from src.shared.schemas.photo_schema import PhotoSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.shared.schemas.work_item_schema import WorkItemSchema
from src.shared.services.storage.save_photo_service import SavePhotoService

logger = logging.getLogger(__name__)


class CreateEvidenceService:
    """Registra una evidencia pendiente: valida, analiza las fotos, calcula banderas y guarda."""

    def __init__(
        self,
        find_work_item_by_id_repository: FindWorkItemByIdRepository,
        find_project_repository: FindProjectRepository,
        list_photos_repository: ListPhotosRepository,
        create_evidence_repository: CreateEvidenceRepository,
        save_photo_service: SavePhotoService,
    ):
        self.find_work_item_by_id_repository = find_work_item_by_id_repository
        self.find_project_repository = find_project_repository
        self.list_photos_repository = list_photos_repository
        self.create_evidence_repository = create_evidence_repository
        self.save_photo_service = save_photo_service

    async def execute(
        self,
        actor: TenantPrincipalSchema,
        project_id: str,
        upload: EvidenceUploadSchema,
    ) -> EvidenceSchema:
        photo_count = len(upload.photos)

        if not MIN_PHOTOS_PER_EVIDENCE <= photo_count <= MAX_PHOTOS_PER_EVIDENCE:
            raise BadRequestException(
                f"Adjunta entre {MIN_PHOTOS_PER_EVIDENCE} y {MAX_PHOTOS_PER_EVIDENCE} fotos",
                "photos",
            )

        project_model = await self.find_project_repository.execute(actor.tenant_id, project_id)

        if project_model is None:
            raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)
        ensure_project_accepts_evidence(project_model.status)
        progress_pct = resolve_evidence_progress(getattr(project_model, "payment_mode", None), upload.progress_pct)

        work_item_model = await self.find_work_item_by_id_repository.execute(
            actor.tenant_id, project_id, upload.work_item_id
        )

        if work_item_model is None:
            raise BadRequestException("La partida no existe", "workItemId")

        work_item = WorkItemSchema.model_validate(work_item_model)
        unknown_criteria = [
            criterion for criterion in upload.criteria_met if criterion not in work_item.criteria
        ]

        if unknown_criteria:
            raise BadRequestException("Hay criterios que no pertenecen a la partida", "criteriaMet")

        analyzed_photos = await asyncio.gather(
            *(
                asyncio.to_thread(
                    analyze_photo_upload,
                    uploaded_photo,
                    settings.max_photo_bytes,
                    settings.photo_url_prefix,
                )
                for uploaded_photo in upload.photos
            )
        )

        existing_photo_models = await self.list_photos_repository.execute(actor.tenant_id, project_id)
        existing_photos = [PhotoSchema.model_validate(model) for model in existing_photo_models]

        registered_at = get_utc_now()
        photos = [analyzed_photo.photo for analyzed_photo in analyzed_photos]
        flags = calculate_evidence_flags(
            photos,
            registered_at,
            build_project_schema(project_model).geofence,
            existing_photos,
        )

        evidence = EvidenceSchema(
            id=f"E-{uuid4().hex[:8]}",
            work_item_id=work_item.id,
            auditor=actor.name,
            auditor_company=actor.company,
            photos=photos,
            result=upload.result,
            criteria_met=upload.criteria_met,
            comment=upload.comment.strip(),
            flags=flags,
            status=EvidenceStatus.PENDING,
            registered_at=registered_at,
            progress_pct=progress_pct,
        )

        try:
            await asyncio.gather(
                *(
                    self.save_photo_service.execute(
                        analyzed_photo.key,
                        analyzed_photo.content,
                        analyzed_photo.content_type,
                    )
                    for analyzed_photo in analyzed_photos
                )
            )
        except Exception as error:
            logger.error("Photo storage failed: error_type=%s", type(error).__name__)

            raise ServiceUnavailableException(
                "No pudimos guardar las fotos. Intenta de nuevo"
            ) from error

        await self.create_evidence_repository.execute(actor.tenant_id, project_id, evidence)

        return evidence
