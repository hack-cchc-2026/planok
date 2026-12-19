from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.project_document_model import ProjectDocument
from src.modules.stored_file.models.stored_file_model import StoredFile


class ListProjectDocumentsRepository:
    """Documentos de un proyecto con su archivo, del más nuevo al más antiguo."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, project_id: str) -> list[tuple[ProjectDocument, StoredFile]]:
        result = await self.session.execute(
            select(ProjectDocument, StoredFile)
            .join(StoredFile, StoredFile.id == ProjectDocument.file_id)
            .where(
                ProjectDocument.tenant_id == tenant_id,
                ProjectDocument.project_id == project_id,
                StoredFile.tenant_id == tenant_id,
            )
            .order_by(ProjectDocument.created_at.desc(), StoredFile.filename)
        )
        return [(document, stored_file) for document, stored_file in result.all()]
