from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.budget_chapter_model import BudgetChapter
from src.modules.project.models.budget_item_model import BudgetItem
from src.modules.project.models.project_model import Project
from src.modules.project.models.work_item_model import WorkItem


class ReplaceProjectPlanRepository:
    """Reemplaza en una sola transacción las partidas y el presupuesto del proyecto, y guarda sus datos."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(
        self,
        project: Project,
        work_items: list[WorkItem],
        chapters: list[BudgetChapter],
        items: list[BudgetItem],
    ) -> Project:
        tenant_id, project_id = project.tenant_id, project.id
        await self.session.execute(
            delete(WorkItem).where(WorkItem.tenant_id == tenant_id, WorkItem.project_id == project_id)
        )
        await self.session.execute(
            delete(BudgetItem).where(BudgetItem.tenant_id == tenant_id, BudgetItem.project_id == project_id)
        )
        await self.session.execute(
            delete(BudgetChapter).where(BudgetChapter.tenant_id == tenant_id, BudgetChapter.project_id == project_id)
        )
        self.session.add(project)
        self.session.add_all(chapters)
        await self.session.flush()
        self.session.add_all(items)
        self.session.add_all(work_items)
        await self.session.commit()
        await self.session.refresh(project)
        return project
