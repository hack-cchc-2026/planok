from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.project_model import Project


class FindProjectRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str) -> Project | None:
        result = await self.session.execute(
            select(Project).where(Project.tenant_id == tenant_id).order_by(Project.id).limit(1)
        )
        return result.scalar_one_or_none()
