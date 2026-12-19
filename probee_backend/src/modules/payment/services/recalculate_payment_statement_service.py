from datetime import datetime

from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.payment.repositories.find_payment_statement_repository import (
    FindPaymentStatementRepository,
)
from src.modules.payment.repositories.list_payment_statements_repository import (
    ListPaymentStatementsRepository,
)
from src.modules.payment.repositories.save_payment_statement_repository import (
    SavePaymentStatementRepository,
)
from src.modules.payment.services.calculate_payment_statement_service import (
    CalculatePaymentStatementService,
)
from src.modules.payment.services.find_payment_project_service import (
    FindPaymentProjectService,
)
from src.shared.constants.payment_constants import (
    PAYMENT_STATEMENT_NOT_FOUND_MESSAGE,
    STATEMENT_NOT_EDITABLE_MESSAGE,
)
from src.shared.enums.payment_statement_status_enum import PaymentStatementStatus
from src.shared.helpers.payment.build_payment_statement_line_models_helper import (
    build_payment_statement_line_models,
)
from src.shared.helpers.payment.build_payment_statement_schema_helper import (
    build_payment_statement_schema,
)
from src.shared.helpers.payment.find_last_approved_statement_helper import (
    find_last_approved_statement,
)
from src.shared.helpers.project.build_project_schema_helper import build_project_schema
from src.shared.schemas.payment_statement_schemas import PaymentStatementSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

EDITABLE_STATUSES = {PaymentStatementStatus.DRAFT.value, PaymentStatementStatus.OBSERVED.value}


class RecalculatePaymentStatementService:
    """Vuelve a calcular un estado de pago en borrador u observado con las evidencias de hoy y los
    datos actuales del contrato. Mantiene su número y su fecha de corte."""

    def __init__(
        self,
        find_payment_project_service: FindPaymentProjectService,
        find_payment_statement_repository: FindPaymentStatementRepository,
        list_payment_statements_repository: ListPaymentStatementsRepository,
        calculate_payment_statement_service: CalculatePaymentStatementService,
        save_payment_statement_repository: SavePaymentStatementRepository,
    ):
        self.find_payment_project_service = find_payment_project_service
        self.find_payment_statement_repository = find_payment_statement_repository
        self.list_payment_statements_repository = list_payment_statements_repository
        self.calculate_payment_statement_service = calculate_payment_statement_service
        self.save_payment_statement_repository = save_payment_statement_repository

    async def execute(
        self,
        principal: TenantPrincipalSchema,
        project_id: str,
        statement_id: str,
        now: datetime,
    ) -> PaymentStatementSchema:
        project = await self.find_payment_project_service.execute(principal.tenant_id, project_id, for_change=True)
        # Se lee antes de guardar: el commit vence los datos cargados del proyecto.
        project_info = build_project_schema(project)
        statement = await self.find_payment_statement_repository.execute(principal.tenant_id, project_id, statement_id)
        if statement is None:
            raise NotFoundException(PAYMENT_STATEMENT_NOT_FOUND_MESSAGE)
        if statement.status not in EDITABLE_STATUSES:
            raise ConflictException(STATEMENT_NOT_EDITABLE_MESSAGE)

        statements = await self.list_payment_statements_repository.execute(principal.tenant_id, project_id)
        previous = find_last_approved_statement(statements, before_number=statement.number)
        calculated = await self.calculate_payment_statement_service.execute(project, statement.cutoff_date, previous)

        statement.payment_mode = calculated.payment_mode.value
        statement.currency = calculated.contract.currency
        statement.uf_value = calculated.contract.uf_value
        statement.overhead_pct = calculated.contract.overhead_pct
        statement.profit_pct = calculated.contract.profit_pct
        statement.retention_pct = calculated.contract.retention_pct
        statement.vat_pct = calculated.contract.vat_pct
        statement.totals = calculated.totals.model_dump(mode="json")
        statement.warnings = calculated.warnings
        statement.created_at = now
        statement.created_by = principal.name

        saved = await self.save_payment_statement_repository.execute(
            statement,
            build_payment_statement_line_models(principal.tenant_id, project_id, statement.id, calculated.lines),
        )
        return build_payment_statement_schema(saved, project_info)
