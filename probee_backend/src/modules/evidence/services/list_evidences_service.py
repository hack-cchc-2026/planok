from datetime import datetime, timezone

from src.modules.evidence.repositories.list_evidences_repository import (
    ListEvidencesRepository,
)
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.helpers.files.resolve_photo_urls_helper import resolve_photo_urls
from src.shared.schemas.evidence_schema import EvidenceSchema


class ListEvidencesService:
    def __init__(self, list_evidences_repository: ListEvidencesRepository):
        self.list_evidences_repository = list_evidences_repository

    async def execute(
        self,
        tenant_id: str,
        status: EvidenceStatus | None = None,
        work_item_id: str | None = None,
    ) -> list[EvidenceSchema]:
        evidences = await self.list_evidences_repository.execute(tenant_id, status, work_item_id)

        now = datetime.now(timezone.utc)
        return [
            resolve_photo_urls(EvidenceSchema.model_validate(evidence), tenant_id, now)
            for evidence in evidences
        ]
