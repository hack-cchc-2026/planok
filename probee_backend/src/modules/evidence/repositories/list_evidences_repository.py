from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.evidence.models.evidence_model import Evidence
from src.shared.enums.evidence_status_enum import EvidenceStatus


class ListEvidencesRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(
        self,
        tenant_id: str,
        project_id: str,
        status: EvidenceStatus | None = None,
        work_item_id: str | None = None,
    ) -> list[Evidence]:
        query = (
            select(Evidence)
            .where(Evidence.tenant_id == tenant_id, Evidence.project_id == project_id)
            .order_by(Evidence.registered_at, Evidence.id)
        )

        if status is not None:
            query = query.where(Evidence.status == status.value)

        if work_item_id is not None:
            query = query.where(Evidence.work_item_id == work_item_id)

        result = await self.session.execute(query)
        return list(result.scalars().all())
