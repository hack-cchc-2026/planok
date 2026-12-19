from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.tenant.models.tenant_model import Tenant


class FindTenantBySlugRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, slug: str) -> Tenant | None:
        result = await self.session.execute(select(Tenant).where(Tenant.slug == slug))
        return result.scalar_one_or_none()
