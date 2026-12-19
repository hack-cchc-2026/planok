from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.tenant_user.models.tenant_user_model import TenantUser


class ListTenantUsersRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str) -> list[TenantUser]:
        result = await self.session.execute(
            select(TenantUser)
            .where(TenantUser.tenant_id == tenant_id)
            .order_by(TenantUser.name, TenantUser.email)
        )
        return list(result.scalars().all())
