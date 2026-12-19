from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.stored_file.models.stored_file_model import StoredFile


class FindStoredFileRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, file_id: str) -> StoredFile | None:
        result = await self.session.execute(
            select(StoredFile).where(StoredFile.tenant_id == tenant_id, StoredFile.id == file_id)
        )
        return result.scalar_one_or_none()
