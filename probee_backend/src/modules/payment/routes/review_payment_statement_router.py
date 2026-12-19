from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_permission_guard import require_permission
from src.modules.payment.repositories.find_payment_statement_repository import (
    FindPaymentStatementRepository,
)
from src.modules.payment.repositories.save_payment_statement_repository import (
    SavePaymentStatementRepository,
)
from src.modules.payment.routes.payment_dependencies import payment_project
from src.modules.payment.services.review_payment_statement_service import (
    ReviewPaymentStatementService,
)
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.payment_statement_schemas import (
    PaymentStatementSchema,
    ReviewPaymentStatementSchema,
)
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["payments"])


@router.post(
    "/projects/{project_id}/payment-statements/{statement_id}/review",
    response_model=PaymentStatementSchema,
    status_code=status.HTTP_200_OK,
)
async def review_payment_statement(
    project_id: str,
    statement_id: str,
    request: ReviewPaymentStatementSchema,
    principal: TenantPrincipalSchema = Depends(require_permission(Module.BUDGET, PermissionAction.APPROVE)),
    session: AsyncSession = Depends(get_session),
) -> PaymentStatementSchema:
    return await ReviewPaymentStatementService(
        payment_project(session),
        FindPaymentStatementRepository(session),
        SavePaymentStatementRepository(session),
    ).execute(principal, project_id, statement_id, request, datetime.now(timezone.utc))
