from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.modules.payment.repositories.save_payment_statement_repository import SavePaymentStatementRepository
from src.modules.payment.routes.payment_dependencies import payment_statement_loader
from src.modules.payment.services.review_payment_statement_service import ReviewPaymentStatementService
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.payment_statement_schemas import ObservePaymentStatementSchema, PaymentStatementSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["payments"])

# Aprobar u observar lo hace el mandante (budget:approve).
CAN_APPROVE = require_project_permission(Module.BUDGET, PermissionAction.APPROVE)
BASE = "/projects/{project_id}/payment-statements/{number}"


def _service(session: AsyncSession) -> ReviewPaymentStatementService:
    return ReviewPaymentStatementService(payment_statement_loader(session), SavePaymentStatementRepository(session))


@router.post(f"{BASE}/approve", response_model=PaymentStatementSchema, status_code=status.HTTP_200_OK)
async def approve_payment_statement(
    project_id: str,
    number: int,
    principal: TenantPrincipalSchema = Depends(CAN_APPROVE),
    session: AsyncSession = Depends(get_session),
) -> PaymentStatementSchema:
    return await _service(session).approve(principal, project_id, number, datetime.now(timezone.utc))


@router.post(f"{BASE}/observe", response_model=PaymentStatementSchema, status_code=status.HTTP_200_OK)
async def observe_payment_statement(
    project_id: str,
    number: int,
    request: ObservePaymentStatementSchema,
    principal: TenantPrincipalSchema = Depends(CAN_APPROVE),
    session: AsyncSession = Depends(get_session),
) -> PaymentStatementSchema:
    return await _service(session).observe(principal, project_id, number, request.comment, datetime.now(timezone.utc))
