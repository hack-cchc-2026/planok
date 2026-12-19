from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.tenant.models.tenant_model import Tenant


class SaveTenantRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant: Tenant) -> Tenant:
        self.session.add(tenant)
        await self.session.commit()
        await self.session.refresh(tenant)
        return tenant
