from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_permission_guard import require_permission
from src.modules.payment.repositories.delete_payment_statement_repository import (
    DeletePaymentStatementRepository,
)
from src.modules.payment.repositories.find_payment_statement_repository import (
    FindPaymentStatementRepository,
)
from src.modules.payment.repositories.list_payment_statements_repository import (
    ListPaymentStatementsRepository,
)
from src.modules.payment.repositories.save_payment_statement_repository import (
    SavePaymentStatementRepository,
)
from src.modules.payment.routes.payment_dependencies import (
    payment_calculator,
    payment_project,
)
from src.modules.payment.services.create_payment_statement_service import (
    CreatePaymentStatementService,
)
from src.modules.payment.services.delete_payment_statement_service import (
    DeletePaymentStatementService,
)
from src.modules.payment.services.recalculate_payment_statement_service import (
    RecalculatePaymentStatementService,
)
from src.modules.payment.services.submit_payment_statement_service import (
    SubmitPaymentStatementService,
)
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.payment_statement_schemas import (
    CreatePaymentStatementSchema,
    PaymentStatementSchema,
)
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["payments"])

# Preparar, recalcular, enviar y eliminar los hace quien prepara los pagos (budget:write).
CAN_PREPARE = require_permission(Module.BUDGET, PermissionAction.WRITE)


@router.post(
    "/projects/{project_id}/payment-statements",
    response_model=PaymentStatementSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_payment_statement(
    project_id: str,
    request: CreatePaymentStatementSchema,
    principal: TenantPrincipalSchema = Depends(CAN_PREPARE),
    session: AsyncSession = Depends(get_session),
) -> PaymentStatementSchema:
    return await CreatePaymentStatementService(
        payment_project(session),
        ListPaymentStatementsRepository(session),
        payment_calculator(session),
        SavePaymentStatementRepository(session),
    ).execute(principal, project_id, request, datetime.now(timezone.utc))


@router.post(
    "/projects/{project_id}/payment-statements/{statement_id}/recalculate",
    response_model=PaymentStatementSchema,
    status_code=status.HTTP_200_OK,
)
async def recalculate_payment_statement(
    project_id: str,
    statement_id: str,
    principal: TenantPrincipalSchema = Depends(CAN_PREPARE),
    session: AsyncSession = Depends(get_session),
) -> PaymentStatementSchema:
    return await RecalculatePaymentStatementService(
        payment_project(session),
        FindPaymentStatementRepository(session),
        ListPaymentStatementsRepository(session),
        payment_calculator(session),
        SavePaymentStatementRepository(session),
    ).execute(principal, project_id, statement_id, datetime.now(timezone.utc))


@router.post(
    "/projects/{project_id}/payment-statements/{statement_id}/submit",
    response_model=PaymentStatementSchema,
    status_code=status.HTTP_200_OK,
)
async def submit_payment_statement(
    project_id: str,
    statement_id: str,
    principal: TenantPrincipalSchema = Depends(CAN_PREPARE),
    session: AsyncSession = Depends(get_session),
) -> PaymentStatementSchema:
    return await SubmitPaymentStatementService(
        payment_project(session),
        FindPaymentStatementRepository(session),
        SavePaymentStatementRepository(session),
    ).execute(principal, project_id, statement_id, datetime.now(timezone.utc))


@router.delete(
    "/projects/{project_id}/payment-statements/{statement_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def delete_payment_statement(
    project_id: str,
    statement_id: str,
    principal: TenantPrincipalSchema = Depends(CAN_PREPARE),
    session: AsyncSession = Depends(get_session),
) -> Response:
    await DeletePaymentStatementService(
        payment_project(session),
        FindPaymentStatementRepository(session),
        DeletePaymentStatementRepository(session),
    ).execute(principal, project_id, statement_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
