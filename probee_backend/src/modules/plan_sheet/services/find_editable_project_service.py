from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.project.models.project_model import Project
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.helpers.project.ensure_project_is_editable_helper import ensure_project_is_editable


class FindEditableProjectService:
    """El proyecto existe en la organización y no está archivado."""

    def __init__(self, find_project_repository: FindProjectRepository):
        self.find_project_repository = find_project_repository

    async def execute(self, tenant_id: str, project_id: str) -> Project:
        project = await self.find_project_repository.execute(tenant_id, project_id)
        if project is None:
            raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)
        ensure_project_is_editable(project.status)
        return project
