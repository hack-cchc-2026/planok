from datetime import datetime

from src.modules.payment.repositories.list_payment_statements_repository import ListPaymentStatementsRepository
from src.modules.payment.repositories.save_payment_statement_repository import SavePaymentStatementRepository
from src.modules.payment.services.calculate_payment_statement_service import CalculatePaymentStatementService
from src.modules.payment.services.payment_statement_context import EDITABLE_STATUSES, LoadPaymentStatementService
from src.shared.constants.payment_constants import STATEMENT_NOT_EDITABLE_MESSAGE
from src.shared.helpers.payment.apply_payment_statement_calculation_helper import apply_payment_statement_calculation
from src.shared.helpers.payment.build_payment_statement_line_models_helper import build_payment_statement_line_models
from src.shared.helpers.payment.build_payment_statement_schema_helper import build_payment_statement_schema
from src.shared.helpers.payment.sum_previous_amounts_helper import sum_previous_amounts
from src.shared.schemas.payment_statement_schemas import PaymentStatementSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


class RecalculatePaymentStatementService:
    """Vuelve a calcular un borrador (u observado) con las evidencias aprobadas de hoy y el contrato
    actual. Mantiene su número, su fecha de corte y el avance declarado que se editó en él."""

    def __init__(
        self,
        load_payment_statement_service: LoadPaymentStatementService,
        list_payment_statements_repository: ListPaymentStatementsRepository,
        calculate_payment_statement_service: CalculatePaymentStatementService,
        save_payment_statement_repository: SavePaymentStatementRepository,
    ):
        self.load_payment_statement_service = load_payment_statement_service
        self.list_payment_statements_repository = list_payment_statements_repository
        self.calculate_payment_statement_service = calculate_payment_statement_service
        self.save_payment_statement_repository = save_payment_statement_repository

    async def execute(
        self,
        principal: TenantPrincipalSchema,
        project_id: str,
        number: int,
        now: datetime,
    ) -> PaymentStatementSchema:
        context = await self.load_payment_statement_service.execute(
            principal.tenant_id, project_id, number, EDITABLE_STATUSES, STATEMENT_NOT_EDITABLE_MESSAGE
        )
        statement = context.statement
        statements = await self.list_payment_statements_repository.execute(principal.tenant_id, project_id)
        declared = {line.work_item_id: line.declared_pct for line in statement.lines}
        calculated = await self.calculate_payment_statement_service.execute(
            context.project,
            statement.cutoff_date,
            sum_previous_amounts(statements, before_number=statement.number),
            declared,
        )
        statement.payment_mode = calculated.payment_mode.value
        apply_payment_statement_calculation(
            statement, calculated.contract, calculated.totals, calculated.totals_clp, calculated.warnings
        )
        statement.prepared_at = now
        statement.prepared_by = principal.name
        statement.prepared_by_company = principal.company
        saved = await self.save_payment_statement_repository.execute(
            statement,
            build_payment_statement_line_models(principal.tenant_id, project_id, statement.id, calculated.lines),
        )
        return build_payment_statement_schema(saved, context.project_info)
