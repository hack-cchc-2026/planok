from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.evidence.models.evidence_model import Evidence


class CountProjectEvidencesRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, project_id: str) -> int:
        result = await self.session.execute(
            select(func.count()).select_from(Evidence).where(
                Evidence.tenant_id == tenant_id,
                Evidence.project_id == project_id,
            )
        )
        return int(result.scalar_one())
