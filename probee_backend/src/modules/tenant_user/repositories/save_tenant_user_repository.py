from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.tenant_user.models.tenant_user_model import TenantUser


class SaveTenantUserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, user: TenantUser) -> TenantUser:
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user, attribute_names=["permissions", "tenant"])
        return user
