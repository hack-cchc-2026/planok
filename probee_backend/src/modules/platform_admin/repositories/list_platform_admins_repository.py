from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.platform_admin.models.platform_admin_model import PlatformAdmin


class ListPlatformAdminsRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self) -> list[PlatformAdmin]:
        result = await self.session.execute(
            select(PlatformAdmin).order_by(PlatformAdmin.name, PlatformAdmin.email)
        )
        return list(result.scalars().all())
