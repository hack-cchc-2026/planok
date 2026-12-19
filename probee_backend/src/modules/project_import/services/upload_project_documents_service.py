import asyncio
from dataclasses import dataclass
from datetime import datetime

from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.project.models.project_document_model import ProjectDocument
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.project_import.repositories.save_project_document_repository import SaveProjectDocumentRepository
from src.modules.stored_file.services.store_file_service import StoreFileService
from src.shared.constants.file_constants import (
    MAX_DOCUMENT_BYTES,
    PROJECT_DOCUMENT_KINDS,
    UNSUPPORTED_PROJECT_DOCUMENT_MESSAGE,
)
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.constants.project_import_constants import (
    IMPORT_NO_FILES_MESSAGE,
    IMPORT_TOO_MANY_FILES_MESSAGE,
    MAX_IMPORT_FILES,
)
from src.shared.enums.file_category_enum import FileCategory
from src.shared.enums.file_kind_enum import FileKind
from src.shared.enums.project_document_type_enum import ProjectDocumentType
from src.shared.helpers.imports.classify_project_document_helper import classify_project_document
from src.shared.helpers.imports.read_budget_workbook_helper import read_budget_workbook
from src.shared.helpers.imports.read_gantt_workbook_helper import read_gantt_workbook
from src.shared.helpers.project.ensure_project_is_draft_helper import ensure_project_is_draft
from src.shared.schemas.import_proposal_schemas import ProposalDocumentSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


@dataclass
class UploadedDocument:
    data: bytes
    filename: str | None
    # Tipo que eligió la persona; sin él se reconoce por el contenido o el nombre.
    doc_type: ProjectDocumentType | None = None


def _recognize_workbook(data: bytes) -> ProjectDocumentType | None:
    if read_gantt_workbook(data, "") is not None:
        return ProjectDocumentType.GANTT
    if read_budget_workbook(data, "") is not None:
        return ProjectDocumentType.BUDGET
    return None


class UploadProjectDocumentsService:
    """Guarda los documentos de un proyecto en borrador y reconoce de qué tipo es cada uno."""

    def __init__(
        self,
        find_project_repository: FindProjectRepository,
        store_file_service: StoreFileService,
        save_project_document_repository: SaveProjectDocumentRepository,
    ):
        self.find_project_repository = find_project_repository
        self.store_file_service = store_file_service
        self.save_project_document_repository = save_project_document_repository

    async def execute(
        self,
        principal: TenantPrincipalSchema,
        project_id: str,
        uploads: list[UploadedDocument],
        now: datetime,
    ) -> list[ProposalDocumentSchema]:
        if not uploads:
            raise BadRequestException(IMPORT_NO_FILES_MESSAGE, "files")
        if len(uploads) > MAX_IMPORT_FILES:
            raise BadRequestException(IMPORT_TOO_MANY_FILES_MESSAGE, "files")

        project = await self.find_project_repository.execute(principal.tenant_id, project_id)
        if project is None:
            raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)
        ensure_project_is_draft(project.status)

        documents = []
        for upload in uploads:
            stored_file = await self.store_file_service.execute(
                principal,
                FileCategory.DOCUMENT,
                upload.data,
                upload.filename,
                "",
                PROJECT_DOCUMENT_KINDS,
                MAX_DOCUMENT_BYTES,
                now,
                UNSUPPORTED_PROJECT_DOCUMENT_MESSAGE,
                project_id=project_id,
            )
            kind = FileKind(stored_file.kind)
            doc_type = upload.doc_type
            if doc_type is None:
                workbook_type = await asyncio.to_thread(_recognize_workbook, upload.data) if kind == FileKind.XLSX else None
                doc_type = classify_project_document(stored_file.filename, kind, workbook_type)

            await self.save_project_document_repository.execute(
                ProjectDocument(
                    tenant_id=principal.tenant_id,
                    project_id=project_id,
                    file_id=stored_file.id,
                    doc_type=doc_type.value,
                    created_at=now,
                    created_by=principal.user_id,
                )
            )
            documents.append(ProposalDocumentSchema(file_id=stored_file.id, filename=stored_file.filename, doc_type=doc_type))

        return documents
