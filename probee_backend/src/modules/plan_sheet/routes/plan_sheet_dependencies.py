"""Arma los servicios de láminas con la sesión de la petición."""

from sqlalchemy.ext.asyncio import AsyncSession

from src.core.clients.storage_client import get_storage_client
from src.modules.plan_sheet.repositories.count_zone_work_items_repository import CountZoneWorkItemsRepository
from src.modules.plan_sheet.services.find_editable_project_service import FindEditableProjectService
from src.modules.plan_sheet.services.store_sheet_image_service import StoreSheetImageService
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.project_import.repositories.save_project_document_repository import SaveProjectDocumentRepository
from src.modules.stored_file.repositories.save_stored_file_repository import SaveStoredFileRepository
from src.modules.stored_file.services.store_file_service import StoreFileService


def editable_project(session: AsyncSession) -> FindEditableProjectService:
    return FindEditableProjectService(FindProjectRepository(session))


def sheet_image_store(session: AsyncSession) -> StoreSheetImageService:
    return StoreSheetImageService(
        StoreFileService(SaveStoredFileRepository(session), get_storage_client()),
        SaveProjectDocumentRepository(session),
    )


def zone_work_item_counts(session: AsyncSession) -> CountZoneWorkItemsRepository:
    return CountZoneWorkItemsRepository(session)
