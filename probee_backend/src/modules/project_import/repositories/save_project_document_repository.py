from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.project_document_model import ProjectDocument


class SaveProjectDocumentRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, document: ProjectDocument) -> ProjectDocument:
        self.session.add(document)
        await self.session.commit()
        return document
