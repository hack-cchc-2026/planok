from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.work_item_model import WorkItem


class ListWorkItemsRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self) -> list[WorkItem]:
        result = await self.session.execute(select(WorkItem).order_by(WorkItem.id))

        return list(result.scalars().all())
