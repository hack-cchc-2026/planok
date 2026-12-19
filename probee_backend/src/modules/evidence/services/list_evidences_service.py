from src.modules.evidence.repositories.list_evidences_repository import (
    ListEvidencesRepository,
)
from src.shared.enums.evidence_status_enum import EvidenceStatus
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

        return [EvidenceSchema.model_validate(evidence) for evidence in evidences]
