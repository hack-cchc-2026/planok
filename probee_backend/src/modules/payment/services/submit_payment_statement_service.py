from datetime import datetime

from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.payment.repositories.find_payment_statement_repository import (
    FindPaymentStatementRepository,
)
from src.modules.payment.repositories.save_payment_statement_repository import (
    SavePaymentStatementRepository,
)
from src.modules.payment.services.find_payment_project_service import (
    FindPaymentProjectService,
)
from src.shared.constants.payment_constants import (
    PAYMENT_STATEMENT_NOT_FOUND_MESSAGE,
    STATEMENT_NOT_SUBMITTABLE_MESSAGE,
)
from src.shared.enums.payment_statement_status_enum import PaymentStatementStatus
from src.shared.helpers.payment.build_payment_statement_schema_helper import (
    build_payment_statement_schema,
)
from src.shared.helpers.project.build_project_schema_helper import build_project_schema
from src.shared.schemas.payment_statement_schemas import PaymentStatementSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

SUBMITTABLE_STATUSES = {PaymentStatementStatus.DRAFT.value, PaymentStatementStatus.OBSERVED.value}


class SubmitPaymentStatementService:
    """La constructora envía al mandante un estado de pago en borrador u observado."""

    def __init__(
        self,
        find_payment_project_service: FindPaymentProjectService,
        find_payment_statement_repository: FindPaymentStatementRepository,
        save_payment_statement_repository: SavePaymentStatementRepository,
    ):
        self.find_payment_project_service = find_payment_project_service
        self.find_payment_statement_repository = find_payment_statement_repository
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
        if statement.status not in SUBMITTABLE_STATUSES:
            raise ConflictException(STATEMENT_NOT_SUBMITTABLE_MESSAGE)

        statement.status = PaymentStatementStatus.SUBMITTED.value
        statement.submitted_at = now
        statement.submitted_by = principal.name
        saved = await self.save_payment_statement_repository.execute(statement)
        return build_payment_statement_schema(saved, project_info)
