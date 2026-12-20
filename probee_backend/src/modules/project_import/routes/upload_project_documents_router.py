from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.clients.storage_client import get_storage_client
from src.core.database import get_session
from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.guards.require_project_permission_guard import require_project_permission
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.project_import.repositories.save_project_document_repository import SaveProjectDocumentRepository
from src.modules.project_import.services.upload_project_documents_service import (
    UploadedDocument,
    UploadProjectDocumentsService,
)
from src.modules.stored_file.repositories.save_stored_file_repository import SaveStoredFileRepository
from src.modules.stored_file.services.store_file_service import StoreFileService
from src.shared.constants.file_constants import MAX_DOCUMENT_BYTES
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.enums.project_document_type_enum import ProjectDocumentType
from src.shared.schemas.import_proposal_schemas import ProposalDocumentSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["project-import"])


def _doc_type(value: str | None) -> ProjectDocumentType | None:
    if not value:
        return None
    try:
        return ProjectDocumentType(value)
    except ValueError as error:
        raise BadRequestException("Tipo de documento no válido", "docTypes") from error


@router.post(
    "/projects/{project_id}/imports",
    response_model=list[ProposalDocumentSchema],
    status_code=status.HTTP_201_CREATED,
)
async def upload_project_documents(
    project_id: str,
    files: list[UploadFile] = File(...),
    # Tipo de cada archivo en el mismo orden (presupuesto, gantt, ficha, plano, especialidad, otro); vacío = reconocerlo.
    doc_types: list[str] = Form(default=[], alias="docTypes"),
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.PLAN, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> list[ProposalDocumentSchema]:
    uploads = [
        UploadedDocument(
            data=await upload.read(MAX_DOCUMENT_BYTES + 1),
            filename=upload.filename,
            doc_type=_doc_type(doc_types[index] if index < len(doc_types) else None),
        )
        for index, upload in enumerate(files)
    ]
    return await UploadProjectDocumentsService(
        FindProjectRepository(session),
        StoreFileService(SaveStoredFileRepository(session), get_storage_client()),
        SaveProjectDocumentRepository(session),
    ).execute(principal, project_id, uploads, datetime.now(timezone.utc))
