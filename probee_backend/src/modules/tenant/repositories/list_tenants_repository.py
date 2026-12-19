from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.tenant.models.tenant_model import Tenant
from src.modules.tenant_user.models.tenant_user_model import TenantUser


class ListTenantsRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self) -> list[tuple[Tenant, int]]:
        user_count = (
            select(func.count(TenantUser.id))
            .where(TenantUser.tenant_id == Tenant.id)
            .correlate(Tenant)
            .scalar_subquery()
        )
        result = await self.session.execute(
            select(Tenant, user_count).order_by(Tenant.created_at, Tenant.slug)
        )
        return [(tenant, count) for tenant, count in result.all()]
