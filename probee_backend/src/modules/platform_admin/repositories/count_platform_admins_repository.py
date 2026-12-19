from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.platform_admin.models.platform_admin_model import PlatformAdmin


class CountPlatformAdminsRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, only_active: bool = False) -> int:
        query = select(func.count(PlatformAdmin.id))
        if only_active:
            query = query.where(PlatformAdmin.is_active.is_(True))
        result = await self.session.execute(query)
        return result.scalar_one()
