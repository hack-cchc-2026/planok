from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.tenant_user.models.tenant_user_model import TenantUser


class FindTenantUserByEmailRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, email: str) -> TenantUser | None:
        result = await self.session.execute(
            select(TenantUser).where(
                TenantUser.tenant_id == tenant_id,
                TenantUser.email == email.lower(),
            )
        )
        return result.scalar_one_or_none()
