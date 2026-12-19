from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.tenant_user.models.tenant_user_model import TenantUser


class CountTenantUsersRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str) -> int:
        result = await self.session.execute(
            select(func.count(TenantUser.id)).where(TenantUser.tenant_id == tenant_id)
        )
        return result.scalar_one()
