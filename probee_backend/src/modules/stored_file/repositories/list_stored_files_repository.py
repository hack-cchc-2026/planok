from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.stored_file.models.stored_file_model import StoredFile


class ListStoredFilesRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, category: str) -> list[StoredFile]:
        result = await self.session.execute(
            select(StoredFile)
            .where(StoredFile.tenant_id == tenant_id, StoredFile.category == category)
            .order_by(StoredFile.created_at.desc())
        )
        return list(result.scalars().all())
