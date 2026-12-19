from fastapi import APIRouter, Depends, File, Form, Request, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import settings
from src.core.database import get_session
from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.guards.require_permission_guard import require_permission
from src.modules.evidence.repositories.create_evidence_repository import (
    CreateEvidenceRepository,
)
from src.modules.evidence.repositories.list_photos_repository import ListPhotosRepository
from src.modules.evidence.services.create_evidence_service import CreateEvidenceService
from src.modules.project.repositories.find_project_repository import (
    FindProjectRepository,
)
from src.modules.project.repositories.find_work_item_by_id_repository import (
    FindWorkItemByIdRepository,
)
from src.shared.constants.evidence_constants import MAX_COMMENT_LENGTH
from src.shared.enums.result_enum import Result
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.helpers.evidence.parse_criteria_met_helper import parse_criteria_met
from src.shared.helpers.evidence.parse_photos_meta_helper import parse_photos_meta
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.shared.schemas.evidence_upload_schema import EvidenceUploadSchema
from src.shared.schemas.uploaded_photo_schema import UploadedPhotoSchema
from src.shared.services.storage.save_photo_service import SavePhotoService

router = APIRouter(tags=["evidence"])


@router.post(
    "/evidences",
    response_model=EvidenceSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_evidence(
    request: Request,
    work_item_id: str = Form(alias="workItemId"),
    result: Result = Form(),
    criteria_met: str = Form(default="[]", alias="criteriaMet"),
    comment: str = Form(default="", max_length=MAX_COMMENT_LENGTH),
    photos_meta: str = Form(alias="photosMeta"),
    photos: list[UploadFile] = File(),
    actor: TenantPrincipalSchema = Depends(require_permission(Module.EVIDENCE, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> EvidenceSchema:
    parsed_photos_meta = parse_photos_meta(photos_meta)

    if len(parsed_photos_meta) != len(photos):
        raise BadRequestException("Los datos de las fotos no coinciden con las fotos", "photosMeta")

    uploaded_photos = [
        UploadedPhotoSchema(
            content=await photo.read(settings.max_photo_bytes + 1),
            meta=meta,
        )
        for photo, meta in zip(photos, parsed_photos_meta, strict=True)
    ]

    create_evidence_service = CreateEvidenceService(
        FindWorkItemByIdRepository(session),
        FindProjectRepository(session),
        ListPhotosRepository(session),
        CreateEvidenceRepository(session),
        SavePhotoService(request.app.state.storage_client),
    )

    return await create_evidence_service.execute(
        actor,
        EvidenceUploadSchema(
            work_item_id=work_item_id,
            result=result,
            criteria_met=parse_criteria_met(criteria_met),
            comment=comment,
            photos=uploaded_photos,
        ),
    )
