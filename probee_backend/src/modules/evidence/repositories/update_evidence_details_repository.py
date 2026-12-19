from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.evidence.models.evidence_model import Evidence


class UpdateEvidenceDetailsRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, evidence: Evidence, result: str, criteria_met: list[str], comment: str) -> Evidence:
        evidence.result = result
        evidence.criteria_met = criteria_met
        evidence.comment = comment
        await self.session.commit()
        return evidence
