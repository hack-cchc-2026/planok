from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.evidence.models.evidence_model import Evidence


class FindEvidenceByIdRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, project_id: str, evidence_id: str) -> Evidence | None:
        result = await self.session.execute(
            select(Evidence).where(
                Evidence.tenant_id == tenant_id,
                Evidence.project_id == project_id,
                Evidence.id == evidence_id,
            )
        )
        return result.scalar_one_or_none()
