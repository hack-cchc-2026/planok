import json
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.clients.storage_client import get_storage_client
from src.core.database import get_session
from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.guards.require_permission_guard import require_permission
from src.modules.evidence.repositories.list_evidences_repository import ListEvidencesRepository
from src.modules.evidence.repositories.save_evidence_repository import SaveEvidenceRepository
from src.modules.evidence.services.create_evidence_service import PHOTO_KINDS, CreateEvidenceService
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.project.repositories.list_work_items_repository import ListWorkItemsRepository
from src.modules.stored_file.repositories.find_stored_file_repository import (
    FindStoredFileRepository,
)
from src.modules.stored_file.repositories.save_stored_file_repository import (
    SaveStoredFileRepository,
)
from src.modules.stored_file.services.store_file_service import StoreFileService
from src.shared.constants.evidence_constants import MAX_PHOTOS_PER_EVIDENCE
from src.shared.constants.file_constants import MAX_PHOTO_BYTES, UNSUPPORTED_PHOTO_MESSAGE
from src.shared.enums.file_category_enum import FileCategory
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.evidence_command_schemas import CreateEvidenceInputSchema
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["evidence"])


def _parse_json_list(raw: str, field: str) -> list:
    try:
        value = json.loads(raw or "[]")
    except json.JSONDecodeError as error:
        raise BadRequestException(f"El valor de «{field}» no es válido", field) from error
    if not isinstance(value, list):
        raise BadRequestException(f"El valor de «{field}» no es válido", field)
    return value


@router.post("/evidences", response_model=EvidenceSchema, status_code=status.HTTP_201_CREATED)
async def create_evidence(
    work_item_id: str = Form(alias="workItemId"),
    result: str = Form(),
    criteria_met: str = Form(default="[]", alias="criteriaMet"),
    comment: str = Form(default=""),
    photos_meta: str = Form(default="[]", alias="photosMeta"),
    photos: list[UploadFile] = File(...),
    principal: TenantPrincipalSchema = Depends(require_permission(Module.EVIDENCE, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> EvidenceSchema:
    """Multipart: 1 a 3 fotos en «photos» y, en el mismo orden, su ubicación y hora en «photosMeta»."""
    now = datetime.now(timezone.utc)
    if not 1 <= len(photos) <= MAX_PHOTOS_PER_EVIDENCE:
        raise BadRequestException("Adjunta de 1 a 3 fotos", "photos")

    meta = _parse_json_list(photos_meta, "photosMeta")
    store_file_service = StoreFileService(SaveStoredFileRepository(session), get_storage_client())
    photo_inputs = []
    for index, upload in enumerate(photos):
        stored_file = await store_file_service.execute(
            principal,
            FileCategory.EVIDENCE_PHOTO,
            await upload.read(MAX_PHOTO_BYTES + 1),
            upload.filename,
            "",
            PHOTO_KINDS,
            MAX_PHOTO_BYTES,
            now,
            UNSUPPORTED_PHOTO_MESSAGE,
        )
        photo_meta = meta[index] if index < len(meta) and isinstance(meta[index], dict) else {}
        photo_inputs.append({**photo_meta, "fileId": stored_file.id})

    try:
        request = CreateEvidenceInputSchema.model_validate(
            {
                "workItemId": work_item_id,
                "result": result,
                "criteriaMet": _parse_json_list(criteria_met, "criteriaMet"),
                "comment": comment,
                "photos": photo_inputs,
            }
        )
    except ValidationError as error:
        field = str(error.errors()[0]["loc"][0])
        raise BadRequestException(f"El valor de «{field}» no es válido", field) from error

    create_evidence_service = CreateEvidenceService(
        FindProjectRepository(session),
        ListWorkItemsRepository(session),
        ListEvidencesRepository(session),
        FindStoredFileRepository(session),
        SaveEvidenceRepository(session),
        get_storage_client(),
    )
    return await create_evidence_service.execute(principal, request, now)
