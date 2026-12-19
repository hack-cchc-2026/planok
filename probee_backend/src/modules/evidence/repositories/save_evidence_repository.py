from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.evidence.models.evidence_model import Evidence


class SaveEvidenceRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, evidence: Evidence) -> Evidence:
        self.session.add(evidence)
        await self.session.commit()
        # Se cargan las relaciones aquí: en async no se pueden leer después sin una consulta explícita.
        await self.session.refresh(evidence, attribute_names=["photos", "media"])
        return evidence
