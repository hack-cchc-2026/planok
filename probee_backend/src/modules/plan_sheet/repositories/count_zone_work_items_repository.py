from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.work_item_model import WorkItem


class CountZoneWorkItemsRepository:
    """Cuántas partidas tiene asignadas cada recinto del proyecto."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, project_id: str) -> dict[str, int]:
        result = await self.session.execute(
            select(WorkItem.zone_id, func.count())
            .where(WorkItem.tenant_id == tenant_id, WorkItem.project_id == project_id, WorkItem.zone_id.is_not(None))
            .group_by(WorkItem.zone_id)
        )
        return {zone_id: count for zone_id, count in result.all()}
