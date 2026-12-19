from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.project_model import Project


class ListProjectsRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str) -> list[Project]:
        result = await self.session.execute(
            select(Project).where(Project.tenant_id == tenant_id).order_by(Project.created_at, Project.id)
        )
        return list(result.scalars().all())
