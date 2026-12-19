from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.sheet_layer_model import SheetLayer


class FindSheetLayerRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, project_id: str, sheet_id: str, layer_id: str) -> SheetLayer | None:
        result = await self.session.execute(
            select(SheetLayer).where(
                SheetLayer.tenant_id == tenant_id,
                SheetLayer.project_id == project_id,
                SheetLayer.sheet_id == sheet_id,
                SheetLayer.id == layer_id,
            )
        )
        return result.scalar_one_or_none()
