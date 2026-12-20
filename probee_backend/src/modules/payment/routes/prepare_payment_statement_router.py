from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.modules.payment.repositories.list_payment_statements_repository import ListPaymentStatementsRepository
from src.modules.payment.repositories.save_payment_statement_repository import SavePaymentStatementRepository
from src.modules.payment.routes.payment_dependencies import (
    payment_calculator,
    payment_project,
    payment_statement_loader,
)
from src.modules.payment.services.create_payment_statement_service import CreatePaymentStatementService
from src.modules.payment.services.recalculate_payment_statement_service import RecalculatePaymentStatementService
from src.modules.payment.services.submit_payment_statement_service import SubmitPaymentStatementService
from src.modules.payment.services.update_declared_progress_service import UpdateDeclaredProgressService
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.payment_statement_schemas import (
    CreatePaymentStatementSchema,
    PaymentStatementSchema,
    UpdateDeclaredProgressSchema,
)
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["payments"])

# Preparar, recalcular, editar lo declarado y enviar los hace quien prepara los pagos (budget:write).
CAN_PREPARE = require_project_permission(Module.BUDGET, PermissionAction.WRITE)
BASE = "/projects/{project_id}/payment-statements"


@router.post(BASE, response_model=PaymentStatementSchema, status_code=status.HTTP_201_CREATED)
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


@router.post(f"{BASE}/{{number}}/recalculate", response_model=PaymentStatementSchema, status_code=status.HTTP_200_OK)
async def recalculate_payment_statement(
    project_id: str,
    number: int,
    principal: TenantPrincipalSchema = Depends(CAN_PREPARE),
    session: AsyncSession = Depends(get_session),
) -> PaymentStatementSchema:
    return await RecalculatePaymentStatementService(
        payment_statement_loader(session),
        ListPaymentStatementsRepository(session),
        payment_calculator(session),
        SavePaymentStatementRepository(session),
    ).execute(principal, project_id, number, datetime.now(timezone.utc))


@router.patch(
    f"{BASE}/{{number}}/lines/{{work_item_id}}",
    response_model=PaymentStatementSchema,
    status_code=status.HTTP_200_OK,
)
async def update_declared_progress(
    project_id: str,
    number: int,
    work_item_id: str,
    request: UpdateDeclaredProgressSchema,
    principal: TenantPrincipalSchema = Depends(CAN_PREPARE),
    session: AsyncSession = Depends(get_session),
) -> PaymentStatementSchema:
    return await UpdateDeclaredProgressService(
        payment_statement_loader(session),
        SavePaymentStatementRepository(session),
    ).execute(principal, project_id, number, work_item_id, request, datetime.now(timezone.utc))


@router.post(f"{BASE}/{{number}}/submit", response_model=PaymentStatementSchema, status_code=status.HTTP_200_OK)
async def submit_payment_statement(
    project_id: str,
    number: int,
    principal: TenantPrincipalSchema = Depends(CAN_PREPARE),
    session: AsyncSession = Depends(get_session),
) -> PaymentStatementSchema:
    return await SubmitPaymentStatementService(
        payment_statement_loader(session),
        SavePaymentStatementRepository(session),
    ).execute(principal, project_id, number, datetime.now(timezone.utc))
