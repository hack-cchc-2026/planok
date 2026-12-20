from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.core.guards.require_permission_guard import require_permission
from src.modules.evidence.repositories.find_evidence_by_id_repository import (
    FindEvidenceByIdRepository,
)
from src.modules.evidence.repositories.update_evidence_review_repository import (
    UpdateEvidenceReviewRepository,
)
from src.modules.evidence.services.review_evidence_service import ReviewEvidenceService
from src.modules.project.repositories.find_work_item_by_id_repository import FindWorkItemByIdRepository
from src.modules.project.repositories.find_project_repository import (
    FindProjectRepository,
)
from src.modules.project.repositories.list_projects_repository import ListProjectsRepository
from src.modules.project.services.resolve_default_project_service import (
    ResolveDefaultProjectService,
)
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.review_evidence_schema import ReviewEvidenceSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["evidence"])


def build_review_evidence_service(session: AsyncSession) -> ReviewEvidenceService:
    return ReviewEvidenceService(
        FindEvidenceByIdRepository(session),
        FindProjectRepository(session),
        UpdateEvidenceReviewRepository(session),
        FindWorkItemByIdRepository(session),
    )


@router.patch(
    "/projects/{project_id}/evidences/{evidence_id}",
    response_model=EvidenceSchema,
    status_code=status.HTTP_200_OK,
)
async def review_evidence(
    project_id: str,
    evidence_id: str,
    review: ReviewEvidenceSchema,
    actor: TenantPrincipalSchema = Depends(require_project_permission(Module.REVIEW, PermissionAction.APPROVE)),
    session: AsyncSession = Depends(get_session),
) -> EvidenceSchema:
    return await build_review_evidence_service(session).execute(project_id, evidence_id, actor, review)


@router.patch(
    "/evidences/{evidence_id}",
    response_model=EvidenceSchema,
    status_code=status.HTTP_200_OK,
    deprecated=True,
    summary="Revisa una evidencia del primer proyecto activo (usa /projects/{projectId}/evidences/{id})",
)
async def review_evidence_in_default_project(
    evidence_id: str,
    review: ReviewEvidenceSchema,
    actor: TenantPrincipalSchema = Depends(require_permission(Module.REVIEW, PermissionAction.APPROVE)),
    session: AsyncSession = Depends(get_session),
) -> EvidenceSchema:
    project = await ResolveDefaultProjectService(ListProjectsRepository(session)).execute(actor.tenant_id)
    return await build_review_evidence_service(session).execute(project.id, evidence_id, actor, review)
