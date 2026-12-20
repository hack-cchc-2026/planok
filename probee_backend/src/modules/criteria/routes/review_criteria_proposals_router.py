from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.modules.criteria.routes.criteria_dependencies import review_service, update_service
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.criteria_proposal_schemas import (
    CriteriaProposalSchema,
    ReviewCriteriaResultSchema,
    ReviewCriteriaSchema,
    UpdateCriteriaProposalSchema,
)
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["criteria"])

CAN_WRITE = require_project_permission(Module.PLAN, PermissionAction.WRITE)
BASE = "/projects/{project_id}/criteria-proposals"


@router.post(f"{BASE}/accept", response_model=ReviewCriteriaResultSchema, status_code=status.HTTP_200_OK)
async def accept_criteria_proposals(
    project_id: str,
    request: ReviewCriteriaSchema,
    principal: TenantPrincipalSchema = Depends(CAN_WRITE),
    session: AsyncSession = Depends(get_session),
) -> ReviewCriteriaResultSchema:
    return await review_service(session).accept(principal, project_id, request.ids, datetime.now(timezone.utc))


@router.post(f"{BASE}/discard", response_model=ReviewCriteriaResultSchema, status_code=status.HTTP_200_OK)
async def discard_criteria_proposals(
    project_id: str,
    request: ReviewCriteriaSchema,
    principal: TenantPrincipalSchema = Depends(CAN_WRITE),
    session: AsyncSession = Depends(get_session),
) -> ReviewCriteriaResultSchema:
    return await review_service(session).discard(principal, project_id, request.ids, datetime.now(timezone.utc))


@router.patch(f"{BASE}/{{proposal_id}}", response_model=CriteriaProposalSchema, status_code=status.HTTP_200_OK)
async def update_criteria_proposal(
    project_id: str,
    proposal_id: str,
    request: UpdateCriteriaProposalSchema,
    principal: TenantPrincipalSchema = Depends(CAN_WRITE),
    session: AsyncSession = Depends(get_session),
) -> CriteriaProposalSchema:
    return await update_service(session).execute(principal, project_id, proposal_id, request)
