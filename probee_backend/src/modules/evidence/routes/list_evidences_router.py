from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_any_project_permission
from src.core.guards.require_permission_guard import require_any_permission
from src.modules.evidence.repositories.list_evidences_repository import (
    ListEvidencesRepository,
)
from src.modules.evidence.services.list_evidences_service import ListEvidencesService
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.project.repositories.list_projects_repository import ListProjectsRepository
from src.modules.project.services.resolve_default_project_service import (
    ResolveDefaultProjectService,
)
from src.shared.constants.permission_group_constants import PROJECT_VIEW_PERMISSIONS
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["evidence"])


def build_list_evidences_service(session: AsyncSession) -> ListEvidencesService:
    return ListEvidencesService(FindProjectRepository(session), ListEvidencesRepository(session))


@router.get(
    "/projects/{project_id}/evidences",
    response_model=list[EvidenceSchema],
    status_code=status.HTTP_200_OK,
)
async def list_evidences(
    project_id: str,
    status_filter: EvidenceStatus | None = Query(default=None, alias="status"),
    work_item_id: str | None = Query(default=None, alias="workItemId"),
    principal: TenantPrincipalSchema = Depends(require_any_project_permission(*PROJECT_VIEW_PERMISSIONS)),
    session: AsyncSession = Depends(get_session),
) -> list[EvidenceSchema]:
    return await build_list_evidences_service(session).execute(
        principal.tenant_id, project_id, status_filter, work_item_id
    )


@router.get(
    "/evidences",
    response_model=list[EvidenceSchema],
    status_code=status.HTTP_200_OK,
    deprecated=True,
    summary="Evidencias del primer proyecto activo (usa /projects/{projectId}/evidences)",
)
async def list_evidences_of_default_project(
    status_filter: EvidenceStatus | None = Query(default=None, alias="status"),
    work_item_id: str | None = Query(default=None, alias="workItemId"),
    principal: TenantPrincipalSchema = Depends(require_any_permission(*PROJECT_VIEW_PERMISSIONS)),
    session: AsyncSession = Depends(get_session),
) -> list[EvidenceSchema]:
    project = await ResolveDefaultProjectService(ListProjectsRepository(session)).execute(principal.tenant_id)
    return await build_list_evidences_service(session).execute(
        principal.tenant_id, project.id, status_filter, work_item_id
    )
