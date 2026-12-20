import asyncio
from datetime import datetime

from src.core.clients.storage_client import StorageClient
from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.evidence.models.evidence_model import Evidence
from src.modules.evidence.models.evidence_photo_model import EvidencePhoto
from src.modules.evidence.repositories.list_evidences_repository import ListEvidencesRepository
from src.modules.evidence.repositories.save_evidence_repository import SaveEvidenceRepository
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.project.repositories.list_work_items_repository import ListWorkItemsRepository
from src.modules.stored_file.repositories.find_stored_file_repository import (
    FindStoredFileRepository,
)
from src.shared.constants.file_constants import IMAGE_KINDS, UNSUPPORTED_PHOTO_MESSAGE
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.file_kind_enum import FileKind
from src.shared.helpers.files.calculate_perceptual_hash_helper import calculate_perceptual_hash
from src.shared.helpers.files.resolve_photo_urls_helper import FILE_URL_PREFIX, resolve_photo_urls
from src.shared.helpers.project.build_project_schema_helper import build_project_schema
from src.shared.helpers.payment.resolve_evidence_progress_helper import resolve_evidence_progress
from src.shared.helpers.project.ensure_project_accepts_evidence_helper import ensure_project_accepts_evidence
from src.shared.helpers.rules.calculate_evidence_flags_helper import calculate_evidence_flags
from src.shared.helpers.rules.next_evidence_id_helper import next_evidence_id
from src.shared.schemas.evidence_command_schemas import CreateEvidenceInputSchema
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.photo_schema import PhotoSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

# Las fotos de evidencia no pueden ser GIF (no tienen fotos reales de obra).
PHOTO_KINDS = IMAGE_KINDS - {FileKind.GIF}


def _file_captured_at(file_metadata: dict) -> datetime | None:
    value = file_metadata.get("capturedAt")
    try:
        return datetime.fromisoformat(value) if value else None
    except ValueError:
        return None


class CreateEvidenceFromFilesService:
    """Registra una evidencia desde fotos ya guardadas (asistente y MCP). El servidor recalcula huellas y banderas (RN-6) sin confiar en el cliente."""

    def __init__(
        self,
        find_project_repository: FindProjectRepository,
        list_work_items_repository: ListWorkItemsRepository,
        list_evidences_repository: ListEvidencesRepository,
        find_stored_file_repository: FindStoredFileRepository,
        save_evidence_repository: SaveEvidenceRepository,
        storage: StorageClient,
    ):
        self.find_project_repository = find_project_repository
        self.list_work_items_repository = list_work_items_repository
        self.list_evidences_repository = list_evidences_repository
        self.find_stored_file_repository = find_stored_file_repository
        self.save_evidence_repository = save_evidence_repository
        self.storage = storage

    async def execute(
        self,
        principal: TenantPrincipalSchema,
        project_id: str,
        request: CreateEvidenceInputSchema,
        now: datetime,
    ) -> EvidenceSchema:
        tenant_id = principal.tenant_id
        project_model = await self.find_project_repository.execute(tenant_id, project_id)
        if project_model is None:
            raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)
        ensure_project_accepts_evidence(project_model.status)
        progress_pct = resolve_evidence_progress(getattr(project_model, "payment_mode", None), request.progress_pct)
        project = build_project_schema(project_model)

        work_items = {
            item.id: item for item in await self.list_work_items_repository.execute(tenant_id, project_id)
        }
        work_item = work_items.get(request.work_item_id)
        if work_item is None:
            raise BadRequestException("La partida no existe", "workItemId")

        unknown_criteria = set(request.criteria_met) - set(work_item.criteria)
        if unknown_criteria:
            raise BadRequestException("Hay criterios que no son de esta partida", "criteriaMet")

        photos: list[PhotoSchema] = []
        for photo_input in request.photos:
            stored_file = await self.find_stored_file_repository.execute(tenant_id, photo_input.file_id)
            if stored_file is None:
                raise BadRequestException("No se encontró una de las fotos", "photos")
            if FileKind(stored_file.kind) not in PHOTO_KINDS:
                raise BadRequestException(UNSUPPORTED_PHOTO_MESSAGE, "photos")
            data = await self.storage.load(stored_file.storage_key)
            # Lo que entrega la persona manda; si falta, se usa lo que trae el archivo (EXIF).
            file_metadata = (stored_file.summary or {}).get("metadata") or {}
            has_input_position = photo_input.lat is not None and photo_input.lon is not None
            use_file_position = not has_input_position and "lat" in file_metadata and "lon" in file_metadata
            photos.append(
                PhotoSchema(
                    url=f"{FILE_URL_PREFIX}{stored_file.id}",
                    hash=stored_file.sha256,
                    perceptual_hash=await asyncio.to_thread(calculate_perceptual_hash, data),
                    lat=file_metadata["lat"] if use_file_position else photo_input.lat,
                    lon=file_metadata["lon"] if use_file_position else photo_input.lon,
                    captured_at=photo_input.captured_at or _file_captured_at(file_metadata) or now,
                )
            )

        # Los ids E1, E2... y la búsqueda de fotos repetidas son por proyecto.
        existing = await self.list_evidences_repository.execute(tenant_id, project_id)
        other_photos = [PhotoSchema.model_validate(photo) for evidence in existing for photo in evidence.photos]
        flags = calculate_evidence_flags(photos, now, project.geofence, other_photos)

        evidence = await self.save_evidence_repository.execute(
            Evidence(
                tenant_id=tenant_id,
                project_id=project_id,
                id=next_evidence_id([item.id for item in existing]),
                work_item_id=work_item.id,
                auditor=principal.name,
                auditor_company=principal.company,
                result=request.result.value,
                criteria_met=list(dict.fromkeys(request.criteria_met)),
                comment=request.comment.strip(),
                flags=[flag.value for flag in flags],
                status=EvidenceStatus.PENDING.value,
                registered_at=now,
                progress_pct=progress_pct,
                photos=[
                    EvidencePhoto(
                        tenant_id=tenant_id,
                        project_id=project_id,
                        position=position,
                        **photo.model_dump(),
                    )
                    for position, photo in enumerate(photos)
                ],
            )
        )
        return resolve_photo_urls(EvidenceSchema.model_validate(evidence), tenant_id, now)
