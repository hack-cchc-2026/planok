from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.evidence.models.evidence_photo_model import EvidencePhoto


class ListPhotosRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str) -> list[EvidencePhoto]:
        result = await self.session.execute(select(EvidencePhoto).where(EvidencePhoto.tenant_id == tenant_id).order_by(EvidencePhoto.id))

        return list(result.scalars().all())
