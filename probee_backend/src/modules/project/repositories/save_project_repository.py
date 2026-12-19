from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.project.models.project_model import Project


class SaveProjectRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, project: Project) -> Project:
        self.session.add(project)
        await self.session.commit()
        await self.session.refresh(project)
        return project
