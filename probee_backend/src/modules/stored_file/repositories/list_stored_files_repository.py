from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.stored_file.models.stored_file_model import StoredFile


class ListStoredFilesRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, category: str, project_id: str | None = None) -> list[StoredFile]:
        """Archivos de la organización de una categoría; con project_id, solo los de ese proyecto."""
        query = select(StoredFile).where(StoredFile.tenant_id == tenant_id, StoredFile.category == category)
        if project_id is not None:
            query = query.where(StoredFile.project_id == project_id)
        result = await self.session.execute(query.order_by(StoredFile.created_at.desc()))
        return list(result.scalars().all())
