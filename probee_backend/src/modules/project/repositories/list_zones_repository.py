from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.zone_model import Zone


class ListZonesRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, project_id: str) -> list[Zone]:
        result = await self.session.execute(
            select(Zone)
            .where(Zone.tenant_id == tenant_id, Zone.project_id == project_id)
            .order_by(Zone.id)
        )
        return list(result.scalars().all())
