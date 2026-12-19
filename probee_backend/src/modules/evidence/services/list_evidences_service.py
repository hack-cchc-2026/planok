from datetime import datetime, timezone

from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.evidence.repositories.list_evidences_repository import (
    ListEvidencesRepository,
)
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.helpers.files.resolve_photo_urls_helper import resolve_photo_urls
from src.shared.schemas.evidence_schema import EvidenceSchema


class ListEvidencesService:
    def __init__(
        self,
        find_project_repository: FindProjectRepository,
        list_evidences_repository: ListEvidencesRepository,
    ):
        self.find_project_repository = find_project_repository
        self.list_evidences_repository = list_evidences_repository

    async def execute(
        self,
        tenant_id: str,
        project_id: str,
        status: EvidenceStatus | None = None,
        work_item_id: str | None = None,
    ) -> list[EvidenceSchema]:
        project = await self.find_project_repository.execute(tenant_id, project_id)
        if project is None:
            raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)

        evidences = await self.list_evidences_repository.execute(tenant_id, project_id, status, work_item_id)

        now = datetime.now(timezone.utc)
        return [
            resolve_photo_urls(EvidenceSchema.model_validate(evidence), tenant_id, now)
            for evidence in evidences
        ]
