from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.evidence.models.evidence_model import Evidence
from src.shared.schemas.evidence_review_schema import EvidenceReviewSchema


class UpdateEvidenceReviewRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, evidence: Evidence, review: EvidenceReviewSchema) -> Evidence:
        evidence.status = review.status.value
        evidence.reviewed_by = review.reviewed_by
        evidence.reviewed_by_company = review.reviewed_by_company
        evidence.reviewed_at = review.reviewed_at
        evidence.rejection_reason = review.rejection_reason
        if review.result is not None:
            evidence.declared_result = evidence.declared_result or evidence.result
            evidence.result = review.result.value
            if review.criteria_met is not None:
                evidence.criteria_met = review.criteria_met
        if review.progress_pct is not None:
            evidence.progress_pct = review.progress_pct
        await self.session.commit()

        return evidence
