from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.project_model import Project


class FindProjectRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, project_id: str) -> Project | None:
        result = await self.session.execute(
            select(Project).where(Project.tenant_id == tenant_id, Project.id == project_id)
        )
        return result.scalar_one_or_none()
