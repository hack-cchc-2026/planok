from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.budget_chapter_model import BudgetChapter


class ListBudgetChaptersRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, project_id: str) -> list[BudgetChapter]:
        result = await self.session.execute(
            select(BudgetChapter)
            .where(BudgetChapter.tenant_id == tenant_id, BudgetChapter.project_id == project_id)
            .order_by(BudgetChapter.position)
        )
        return list(result.scalars().all())
