from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.platform_admin.models.platform_admin_model import PlatformAdmin


class FindPlatformAdminByEmailRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, email: str) -> PlatformAdmin | None:
        result = await self.session.execute(
            select(PlatformAdmin).where(PlatformAdmin.email == email.lower())
        )
        return result.scalar_one_or_none()
