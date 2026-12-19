from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.plan_sheet_model import PlanSheet
from src.modules.project.models.sheet_layer_model import SheetLayer


class SavePlanEntityRepository:
    """Guarda una lámina o una capa, nueva o cambiada."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, entity: PlanSheet | SheetLayer) -> PlanSheet | SheetLayer:
        self.session.add(entity)
        await self.session.commit()
        await self.session.refresh(entity)
        return entity
