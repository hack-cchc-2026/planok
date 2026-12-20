from datetime import datetime

from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.conflict_exception import ConflictException
from src.modules.payment.models.payment_statement_model import PaymentStatement
from src.modules.payment.repositories.list_payment_statements_repository import ListPaymentStatementsRepository
from src.modules.payment.repositories.save_payment_statement_repository import SavePaymentStatementRepository
from src.modules.payment.services.calculate_payment_statement_service import CalculatePaymentStatementService
from src.modules.payment.services.find_payment_project_service import FindPaymentProjectService
from src.shared.constants.payment_constants import (
    CUTOFF_BEFORE_PREVIOUS_MESSAGE,
    OPEN_STATEMENT_MESSAGE,
    PAYMENTS_NEED_ACTIVE_PROJECT_MESSAGE,
)
from src.shared.enums.payment_statement_status_enum import PaymentStatementStatus
from src.shared.enums.project_status_enum import ProjectStatus
from src.shared.helpers.payment.apply_payment_statement_calculation_helper import apply_payment_statement_calculation
from src.shared.helpers.payment.build_payment_statement_line_models_helper import build_payment_statement_line_models
from src.shared.helpers.payment.build_payment_statement_schema_helper import build_payment_statement_schema
from src.shared.helpers.payment.sum_previous_amounts_helper import find_last_approved_statement, sum_previous_amounts
from src.shared.helpers.project.build_project_schema_helper import build_project_schema
from src.shared.helpers.project.resolve_project_today_helper import resolve_project_today
from src.shared.schemas.payment_statement_schemas import CreatePaymentStatementSchema, PaymentStatementSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


class CreatePaymentStatementService:
    """Prepara el siguiente estado de pago (número correlativo) en borrador a una fecha de corte.

    Hay a lo más uno sin aprobar por proyecto, y su fecha de corte va después de la del último
    aprobado. "Anterior" es lo pagado en los aprobados antes que él.
    """

    def __init__(
        self,
        find_payment_project_service: FindPaymentProjectService,
        list_payment_statements_repository: ListPaymentStatementsRepository,
        calculate_payment_statement_service: CalculatePaymentStatementService,
        save_payment_statement_repository: SavePaymentStatementRepository,
    ):
        self.find_payment_project_service = find_payment_project_service
        self.list_payment_statements_repository = list_payment_statements_repository
        self.calculate_payment_statement_service = calculate_payment_statement_service
        self.save_payment_statement_repository = save_payment_statement_repository

    async def execute(
        self,
        principal: TenantPrincipalSchema,
        project_id: str,
        request: CreatePaymentStatementSchema,
        now: datetime,
    ) -> PaymentStatementSchema:
        project = await self.find_payment_project_service.execute(principal.tenant_id, project_id, for_change=True)
        project_info = build_project_schema(project)
        if project.status != ProjectStatus.ACTIVE.value:
            raise ConflictException(PAYMENTS_NEED_ACTIVE_PROJECT_MESSAGE)

        statements = await self.list_payment_statements_repository.execute(principal.tenant_id, project_id)
        open_statement = next(
            (statement for statement in statements if statement.status != PaymentStatementStatus.APPROVED.value),
            None,
        )
        if open_statement is not None:
            raise ConflictException(OPEN_STATEMENT_MESSAGE.format(number=f"N° {open_statement.number}"))

        cutoff_date = request.cutoff_date or resolve_project_today(project_info, now)
        previous = find_last_approved_statement(statements)
        if previous is not None and cutoff_date <= previous.cutoff_date:
            raise BadRequestException(
                CUTOFF_BEFORE_PREVIOUS_MESSAGE.format(date=previous.cutoff_date.strftime("%d-%m-%Y")),
                "cutoffDate",
            )

        calculated = await self.calculate_payment_statement_service.execute(
            project, cutoff_date, sum_previous_amounts(statements)
        )
        number = max((statement.number for statement in statements), default=0) + 1
        statement = PaymentStatement(
            tenant_id=principal.tenant_id,
            project_id=project_id,
            id=f"EP-{number}",
            number=number,
            cutoff_date=cutoff_date,
            status=PaymentStatementStatus.DRAFT.value,
            payment_mode=calculated.payment_mode.value,
            prepared_at=now,
            prepared_by=principal.name,
            prepared_by_company=principal.company,
        )
        apply_payment_statement_calculation(
            statement, calculated.contract, calculated.totals, calculated.totals_clp, calculated.warnings
        )
        saved = await self.save_payment_statement_repository.execute(
            statement,
            build_payment_statement_line_models(principal.tenant_id, project_id, statement.id, calculated.lines),
        )
        return build_payment_statement_schema(saved, project_info)
