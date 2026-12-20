from datetime import datetime

from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.payment.repositories.save_payment_statement_repository import SavePaymentStatementRepository
from src.modules.payment.services.calculate_payment_statement_service import recalculate_totals
from src.modules.payment.services.payment_statement_context import EDITABLE_STATUSES, LoadPaymentStatementService
from src.shared.constants.payment_constants import PAYMENT_LINE_NOT_FOUND_MESSAGE, STATEMENT_NOT_EDITABLE_MESSAGE
from src.shared.helpers.payment.apply_payment_statement_calculation_helper import apply_payment_statement_calculation
from src.shared.helpers.payment.build_payment_statement_schema_helper import (
    build_payment_statement_line_schema,
    build_payment_statement_schema,
)
from src.shared.helpers.payment.calculate_payment_statement_totals_helper import ContractFigures
from src.shared.schemas.payment_statement_schemas import PaymentStatementSchema, UpdateDeclaredProgressSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


class UpdateDeclaredProgressService:
    """Cambia el avance que declara la constructora en una línea del borrador. No cambia lo que se
    paga (eso sale de lo verificado): cambia lo declarado y lo que queda por verificar."""

    def __init__(
        self,
        load_payment_statement_service: LoadPaymentStatementService,
        save_payment_statement_repository: SavePaymentStatementRepository,
    ):
        self.load_payment_statement_service = load_payment_statement_service
        self.save_payment_statement_repository = save_payment_statement_repository

    async def execute(
        self,
        principal: TenantPrincipalSchema,
        project_id: str,
        number: int,
        work_item_id: str,
        request: UpdateDeclaredProgressSchema,
        now: datetime,
    ) -> PaymentStatementSchema:
        context = await self.load_payment_statement_service.execute(
            principal.tenant_id, project_id, number, EDITABLE_STATUSES, STATEMENT_NOT_EDITABLE_MESSAGE
        )
        statement = context.statement
        line = next((item for item in statement.lines if item.work_item_id == work_item_id), None)
        if line is None:
            raise NotFoundException(PAYMENT_LINE_NOT_FOUND_MESSAGE)
        line.declared_pct = request.declared_pct

        contract = ContractFigures(
            overhead_pct=statement.overhead_pct,
            profit_pct=statement.profit_pct,
            retention_pct=statement.retention_pct,
            vat_pct=statement.vat_pct,
            currency=statement.currency,
            uf_value=statement.uf_value,
        )
        totals, totals_clp = recalculate_totals(
            [build_payment_statement_line_schema(item) for item in statement.lines], contract
        )
        apply_payment_statement_calculation(statement, contract, totals, totals_clp, list(statement.warnings or []))
        statement.prepared_at = now
        statement.prepared_by = principal.name
        statement.prepared_by_company = principal.company
        saved = await self.save_payment_statement_repository.execute(statement)
        return build_payment_statement_schema(saved, context.project_info)
