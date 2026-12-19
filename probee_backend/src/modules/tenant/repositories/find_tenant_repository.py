from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.tenant.models.tenant_model import Tenant


class FindTenantRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str) -> Tenant | None:
        return await self.session.get(Tenant, tenant_id)
