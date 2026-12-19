from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.platform_admin.models.platform_admin_model import PlatformAdmin


class FindPlatformAdminRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, admin_id: str) -> PlatformAdmin | None:
        return await self.session.get(PlatformAdmin, admin_id)
