from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.work_item_model import WorkItem


class SaveWorkItemRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, work_item: WorkItem) -> WorkItem:
        self.session.add(work_item)
        await self.session.commit()
        await self.session.refresh(work_item)
        return work_item
