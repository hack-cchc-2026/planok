import asyncio
from dataclasses import dataclass
from datetime import datetime

from src.core.exceptions.bad_request_exception import BadRequestException
from src.modules.project.models.project_document_model import ProjectDocument
from src.modules.project_import.repositories.save_project_document_repository import SaveProjectDocumentRepository
from src.modules.stored_file.models.stored_file_model import StoredFile
from src.modules.stored_file.services.store_file_service import StoreFileService
from src.shared.constants.file_constants import MAX_DOCUMENT_BYTES
from src.shared.constants.plan_sheet_constants import (
    SHEET_SOURCE_KINDS,
    SHEET_UNREADABLE_MESSAGE,
    UNSUPPORTED_SHEET_MESSAGE,
)
from src.shared.enums.file_category_enum import FileCategory
from src.shared.enums.file_kind_enum import FileKind
from src.shared.enums.project_document_type_enum import ProjectDocumentType
from src.shared.helpers.plans.render_sheet_source_helper import render_sheet_source
from src.shared.helpers.plans.rendered_sheet import RenderedSheet
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


@dataclass(frozen=True)
class StoredSheetImage:
    source: StoredFile
    image: StoredFile
    rendered: RenderedSheet


class StoreSheetImageService:
    """Guarda el archivo original como documento del proyecto, lo dibuja y guarda la imagen de la lámina."""

    def __init__(
        self,
        store_file_service: StoreFileService,
        save_project_document_repository: SaveProjectDocumentRepository,
    ):
        self.store_file_service = store_file_service
        self.save_project_document_repository = save_project_document_repository

    async def execute(
        self,
        principal: TenantPrincipalSchema,
        project_id: str,
        data: bytes,
        filename: str | None,
        page: int | None,
        doc_type: ProjectDocumentType,
        now: datetime,
        frame: list[float] | None = None,
        line_color: tuple[int, int, int] | None = None,
    ) -> StoredSheetImage:
        source = await self.store_file_service.execute(
            principal,
            FileCategory.DOCUMENT,
            data,
            filename,
            "",
            SHEET_SOURCE_KINDS,
            MAX_DOCUMENT_BYTES,
            now,
            UNSUPPORTED_SHEET_MESSAGE,
            project_id=project_id,
        )
        try:
            rendered = await asyncio.to_thread(render_sheet_source, FileKind(source.kind), data, page, frame, line_color)
        except ValueError as error:
            raise BadRequestException(f"{SHEET_UNREADABLE_MESSAGE}: {error}", "file") from error
        except Exception as error:  # noqa: BLE001 - un archivo dañado se informa, no rompe la petición
            raise BadRequestException(SHEET_UNREADABLE_MESSAGE, "file") from error

        await self.save_project_document_repository.execute(
            ProjectDocument(
                tenant_id=principal.tenant_id,
                project_id=project_id,
                file_id=source.id,
                doc_type=doc_type.value,
                created_at=now,
                created_by=principal.user_id,
            )
        )
        stem = (source.filename.rsplit(".", 1)[0] or "lamina")[:100]
        image = await self.store_file_service.execute(
            principal,
            FileCategory.PLAN_IMAGE,
            rendered.png,
            f"{stem}.png",
            "",
            {FileKind.PNG},
            len(rendered.png) + 1,
            now,
            project_id=project_id,
        )
        return StoredSheetImage(source=source, image=image, rendered=rendered)
