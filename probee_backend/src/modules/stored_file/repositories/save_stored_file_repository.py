from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.stored_file.models.stored_file_model import StoredFile


class SaveStoredFileRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, stored_file: StoredFile) -> StoredFile:
        self.session.add(stored_file)
        await self.session.commit()
        await self.session.refresh(stored_file)
        return stored_file
