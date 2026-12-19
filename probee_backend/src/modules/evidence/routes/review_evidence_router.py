from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_permission_guard import require_permission
from src.modules.evidence.repositories.find_evidence_repository import FindEvidenceRepository
from src.modules.evidence.repositories.save_evidence_repository import SaveEvidenceRepository
from src.modules.evidence.services.review_evidence_service import ReviewEvidenceService
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.evidence_command_schemas import ReviewEvidenceInputSchema
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["evidence"])


@router.patch("/evidences/{evidence_id}", response_model=EvidenceSchema, status_code=status.HTTP_200_OK)
async def review_evidence(
    evidence_id: str,
    request: ReviewEvidenceInputSchema,
    principal: TenantPrincipalSchema = Depends(require_permission(Module.REVIEW, PermissionAction.APPROVE)),
    session: AsyncSession = Depends(get_session),
) -> EvidenceSchema:
    review_evidence_service = ReviewEvidenceService(
        FindEvidenceRepository(session),
        FindProjectRepository(session),
        SaveEvidenceRepository(session),
    )
    return await review_evidence_service.execute(principal, evidence_id, request, datetime.now(timezone.utc))
