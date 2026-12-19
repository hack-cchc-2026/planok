from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.plan_sheet_model import PlanSheet
from src.modules.project.models.sheet_layer_model import SheetLayer
from src.modules.project.models.zone_model import Zone


class DeletePlanEntityRepository:
    """Borra una capa, o una lámina con sus recintos (sus capas caen en cascada)."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, entity: PlanSheet | SheetLayer) -> None:
        if isinstance(entity, PlanSheet):
            await self.session.execute(
                delete(Zone).where(
                    Zone.tenant_id == entity.tenant_id,
                    Zone.project_id == entity.project_id,
                    Zone.sheet_id == entity.id,
                )
            )
        await self.session.delete(entity)
        await self.session.commit()
