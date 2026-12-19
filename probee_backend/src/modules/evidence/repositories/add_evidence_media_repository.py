from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.evidence.models.evidence_media_model import EvidenceMedia
from src.modules.evidence.models.evidence_model import Evidence


class AddEvidenceMediaRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, evidence: Evidence, items: list[EvidenceMedia]) -> Evidence:
        evidence.media.extend(items)
        await self.session.commit()
        await self.session.refresh(evidence, attribute_names=["media"])
        return evidence
