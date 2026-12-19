from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.platform_admin.models.platform_admin_model import PlatformAdmin


class SavePlatformAdminRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, admin: PlatformAdmin) -> PlatformAdmin:
        self.session.add(admin)
        await self.session.commit()
        await self.session.refresh(admin)
        return admin
