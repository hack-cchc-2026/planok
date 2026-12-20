from datetime import datetime

from src.modules.payment.repositories.save_payment_statement_repository import SavePaymentStatementRepository
from src.modules.payment.services.payment_statement_context import LoadPaymentStatementService
from src.shared.constants.payment_constants import STATEMENT_NOT_REVIEWABLE_MESSAGE
from src.shared.enums.payment_statement_status_enum import PaymentStatementStatus
from src.shared.helpers.payment.build_payment_statement_schema_helper import build_payment_statement_schema
from src.shared.schemas.payment_statement_schemas import PaymentStatementSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

SUBMITTED = {PaymentStatementStatus.SUBMITTED.value}


class ReviewPaymentStatementService:
    """El mandante aprueba un estado de pago enviado (ya no se modifica) o lo observa con un comentario."""

    def __init__(
        self,
        load_payment_statement_service: LoadPaymentStatementService,
        save_payment_statement_repository: SavePaymentStatementRepository,
    ):
        self.load_payment_statement_service = load_payment_statement_service
        self.save_payment_statement_repository = save_payment_statement_repository

    async def approve(
        self, principal: TenantPrincipalSchema, project_id: str, number: int, now: datetime
    ) -> PaymentStatementSchema:
        return await self._review(principal, project_id, number, PaymentStatementStatus.APPROVED, None, now)

    async def observe(
        self, principal: TenantPrincipalSchema, project_id: str, number: int, comment: str, now: datetime
    ) -> PaymentStatementSchema:
        return await self._review(principal, project_id, number, PaymentStatementStatus.OBSERVED, comment.strip(), now)

    async def _review(
        self,
        principal: TenantPrincipalSchema,
        project_id: str,
        number: int,
        status: PaymentStatementStatus,
        comment: str | None,
        now: datetime,
    ) -> PaymentStatementSchema:
        context = await self.load_payment_statement_service.execute(
            principal.tenant_id, project_id, number, SUBMITTED, STATEMENT_NOT_REVIEWABLE_MESSAGE
        )
        statement = context.statement
        statement.status = status.value
        statement.review_comment = comment
        statement.reviewed_at = now
        statement.reviewed_by = principal.name
        statement.reviewed_by_company = principal.company
        saved = await self.save_payment_statement_repository.execute(statement)
        return build_payment_statement_schema(saved, context.project_info)
