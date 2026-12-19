from src.modules.project.repositories.list_projects_repository import ListProjectsRepository
from src.shared.schemas.project_summary_schema import ProjectSummarySchema


class ListProjectsService:
    def __init__(self, list_projects_repository: ListProjectsRepository):
        self.list_projects_repository = list_projects_repository

    async def execute(self, tenant_id: str) -> list[ProjectSummarySchema]:
        projects = await self.list_projects_repository.execute(tenant_id)
        return [ProjectSummarySchema.model_validate(project) for project in projects]
