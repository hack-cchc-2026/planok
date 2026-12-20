from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.modules.criteria.repositories.list_criteria_proposals_repository import ListCriteriaProposalsRepository
from src.modules.criteria.services.list_criteria_proposals_service import ListCriteriaProposalsService
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.shared.enums.criteria_proposal_status_enum import CriteriaProposalStatus
from src.shared.enums.criterion_discipline_enum import CriterionDiscipline
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.criteria_proposal_schemas import CriteriaProposalSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["criteria"])


@router.get(
    "/projects/{project_id}/criteria-proposals",
    response_model=list[CriteriaProposalSchema],
    status_code=status.HTTP_200_OK,
)
async def list_criteria_proposals(
    project_id: str,
    level: int | None = Query(default=None),
    discipline: CriterionDiscipline | None = Query(default=None),
    status_filter: CriteriaProposalStatus | None = Query(default=None, alias="status"),
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.PLAN, PermissionAction.READ)),
    session: AsyncSession = Depends(get_session),
) -> list[CriteriaProposalSchema]:
    return await ListCriteriaProposalsService(
        FindProjectRepository(session), ListCriteriaProposalsRepository(session)
    ).execute(principal.tenant_id, project_id, level, discipline, status_filter)
