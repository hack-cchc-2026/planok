from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.zone_model import Zone


class ListZonesRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self) -> list[Zone]:
        result = await self.session.execute(select(Zone).order_by(Zone.id))

        return list(result.scalars().all())
