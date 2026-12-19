from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.project.models.project_model import Project
from src.modules.project.repositories.list_projects_repository import ListProjectsRepository
from src.shared.constants.project_constants import NO_ACTIVE_PROJECT_MESSAGE
from src.shared.helpers.project.pick_default_project_helper import pick_default_project


class ResolveDefaultProjectService:
    """Proyecto que usan las rutas antiguas sin projectId: el primer activo por fecha de creación."""

    def __init__(self, list_projects_repository: ListProjectsRepository):
        self.list_projects_repository = list_projects_repository

    async def execute(self, tenant_id: str) -> Project:
        projects = await self.list_projects_repository.execute(tenant_id)
        project = pick_default_project(projects)

        if project is None:
            raise NotFoundException(NO_ACTIVE_PROJECT_MESSAGE)

        return project
