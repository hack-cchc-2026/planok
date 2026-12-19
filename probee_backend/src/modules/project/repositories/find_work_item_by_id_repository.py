from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.work_item_model import WorkItem


class FindWorkItemByIdRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, project_id: str, work_item_id: str) -> WorkItem | None:
        result = await self.session.execute(
            select(WorkItem).where(
                WorkItem.tenant_id == tenant_id,
                WorkItem.project_id == project_id,
                WorkItem.id == work_item_id,
            )
        )

        return result.scalar_one_or_none()
