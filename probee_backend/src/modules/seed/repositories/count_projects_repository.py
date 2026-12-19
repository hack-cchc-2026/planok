from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.project_model import Project


class CountProjectsRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str) -> int:
        result = await self.session.execute(
            select(func.count()).select_from(Project).where(Project.tenant_id == tenant_id)
        )
        return result.scalar_one()
