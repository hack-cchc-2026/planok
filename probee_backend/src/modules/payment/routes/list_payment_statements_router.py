from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.modules.payment.repositories.find_payment_statement_repository import (
    FindPaymentStatementRepository,
)
from src.modules.payment.repositories.list_payment_statements_repository import (
    ListPaymentStatementsRepository,
)
from src.modules.payment.routes.payment_dependencies import payment_project
from src.modules.payment.services.get_payment_statement_service import (
    GetPaymentStatementService,
)
from src.modules.payment.services.list_payment_statements_service import (
    ListPaymentStatementsService,
)
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.payment_statement_schemas import (
    PaymentStatementSchema,
    PaymentStatementSummarySchema,
)
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["payments"])


@router.get(
    "/projects/{project_id}/payment-statements",
    response_model=list[PaymentStatementSummarySchema],
    status_code=status.HTTP_200_OK,
)
async def list_payment_statements(
    project_id: str,
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.BUDGET, PermissionAction.READ)),
    session: AsyncSession = Depends(get_session),
) -> list[PaymentStatementSummarySchema]:
    return await ListPaymentStatementsService(
        payment_project(session),
        ListPaymentStatementsRepository(session),
    ).execute(principal.tenant_id, project_id)


@router.get(
    "/projects/{project_id}/payment-statements/{number}",
    response_model=PaymentStatementSchema,
    status_code=status.HTTP_200_OK,
)
async def get_payment_statement(
    project_id: str,
    number: int,
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.BUDGET, PermissionAction.READ)),
    session: AsyncSession = Depends(get_session),
) -> PaymentStatementSchema:
    return await GetPaymentStatementService(
        payment_project(session),
        FindPaymentStatementRepository(session),
    ).execute(principal.tenant_id, project_id, number)
