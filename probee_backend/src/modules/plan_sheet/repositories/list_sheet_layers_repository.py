from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.sheet_layer_model import SheetLayer


class ListSheetLayersRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, project_id: str) -> list[SheetLayer]:
        result = await self.session.execute(
            select(SheetLayer)
            .where(SheetLayer.tenant_id == tenant_id, SheetLayer.project_id == project_id)
            .order_by(SheetLayer.position, SheetLayer.created_at)
        )
        return list(result.scalars().all())
