from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_roles_guard import require_roles
from src.modules.evidence.repositories.find_evidence_by_id_repository import (
    FindEvidenceByIdRepository,
)
from src.modules.evidence.repositories.update_evidence_review_repository import (
    UpdateEvidenceReviewRepository,
)
from src.modules.evidence.services.review_evidence_service import ReviewEvidenceService
from src.modules.project.repositories.find_project_repository import (
    FindProjectRepository,
)
from src.shared.enums.role_enum import Role
from src.shared.schemas.actor_schema import ActorSchema
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.review_evidence_schema import ReviewEvidenceSchema

router = APIRouter(tags=["evidence"])


@router.patch(
    "/evidences/{evidence_id}",
    response_model=EvidenceSchema,
    status_code=status.HTTP_200_OK,
)
async def review_evidence(
    evidence_id: str,
    review: ReviewEvidenceSchema,
    actor: ActorSchema = Depends(require_roles(Role.REVIEWER)),
    session: AsyncSession = Depends(get_session),
) -> EvidenceSchema:
    review_evidence_service = ReviewEvidenceService(
        FindEvidenceByIdRepository(session),
        FindProjectRepository(session),
        UpdateEvidenceReviewRepository(session),
    )
    return await review_evidence_service.execute(evidence_id, actor, review)
