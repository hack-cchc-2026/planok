from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.work_item_model import WorkItem


class ListWorkItemsRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, project_id: str) -> list[WorkItem]:
        result = await self.session.execute(
            select(WorkItem)
            .where(WorkItem.tenant_id == tenant_id, WorkItem.project_id == project_id)
            .order_by(WorkItem.id)
        )
        return list(result.scalars().all())
