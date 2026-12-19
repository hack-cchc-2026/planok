from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.project.models.project_model import Project
from src.modules.project.repositories.find_project_repository import (
    FindProjectRepository,
)
from src.shared.constants.payment_constants import PAYMENTS_ARCHIVED_MESSAGE
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.enums.project_status_enum import ProjectStatus


class FindPaymentProjectService:
    """El proyecto existe en la organización. Para cambiar estados de pago, además no está archivado."""

    def __init__(self, find_project_repository: FindProjectRepository):
        self.find_project_repository = find_project_repository

    async def execute(self, tenant_id: str, project_id: str, for_change: bool = False) -> Project:
        project = await self.find_project_repository.execute(tenant_id, project_id)
        if project is None:
            raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)
        if for_change and project.status == ProjectStatus.ARCHIVED.value:
            raise ConflictException(PAYMENTS_ARCHIVED_MESSAGE)
        return project
