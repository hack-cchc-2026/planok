from datetime import datetime

from src.modules.payment.repositories.save_payment_statement_repository import SavePaymentStatementRepository
from src.modules.payment.services.payment_statement_context import EDITABLE_STATUSES, LoadPaymentStatementService
from src.shared.constants.payment_constants import STATEMENT_NOT_SUBMITTABLE_MESSAGE
from src.shared.enums.payment_statement_status_enum import PaymentStatementStatus
from src.shared.helpers.payment.build_payment_statement_schema_helper import build_payment_statement_schema
from src.shared.schemas.payment_statement_schemas import PaymentStatementSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


class SubmitPaymentStatementService:
    """La constructora envía al mandante un estado de pago en borrador (o uno observado, ya corregido)."""

    def __init__(
        self,
        load_payment_statement_service: LoadPaymentStatementService,
        save_payment_statement_repository: SavePaymentStatementRepository,
    ):
        self.load_payment_statement_service = load_payment_statement_service
        self.save_payment_statement_repository = save_payment_statement_repository

    async def execute(
        self, principal: TenantPrincipalSchema, project_id: str, number: int, now: datetime
    ) -> PaymentStatementSchema:
        context = await self.load_payment_statement_service.execute(
            principal.tenant_id, project_id, number, EDITABLE_STATUSES, STATEMENT_NOT_SUBMITTABLE_MESSAGE
        )
        statement = context.statement
        statement.status = PaymentStatementStatus.SUBMITTED.value
        statement.submitted_at = now
        statement.submitted_by = principal.name
        statement.submitted_by_company = principal.company
        saved = await self.save_payment_statement_repository.execute(statement)
        return build_payment_statement_schema(saved, context.project_info)
