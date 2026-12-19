from datetime import datetime

from src.core.exceptions.bad_request_exception import BadRequestException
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
    OBSERVATION_REQUIRED_MESSAGE,
    PAYMENT_STATEMENT_NOT_FOUND_MESSAGE,
    STATEMENT_NOT_REVIEWABLE_MESSAGE,
)
from src.shared.enums.payment_statement_decision_enum import PaymentStatementDecision
from src.shared.enums.payment_statement_status_enum import PaymentStatementStatus
from src.shared.helpers.payment.build_payment_statement_schema_helper import (
    build_payment_statement_schema,
)
from src.shared.helpers.project.build_project_schema_helper import build_project_schema
from src.shared.schemas.payment_statement_schemas import (
    PaymentStatementSchema,
    ReviewPaymentStatementSchema,
)
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


class ReviewPaymentStatementService:
    """El mandante aprueba un estado de pago enviado o lo observa con un motivo."""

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
        request: ReviewPaymentStatementSchema,
        now: datetime,
    ) -> PaymentStatementSchema:
        project = await self.find_payment_project_service.execute(principal.tenant_id, project_id, for_change=True)
        # Se lee antes de guardar: el commit vence los datos cargados del proyecto.
        project_info = build_project_schema(project)
        statement = await self.find_payment_statement_repository.execute(principal.tenant_id, project_id, statement_id)
        if statement is None:
            raise NotFoundException(PAYMENT_STATEMENT_NOT_FOUND_MESSAGE)
        if statement.status != PaymentStatementStatus.SUBMITTED.value:
            raise ConflictException(STATEMENT_NOT_REVIEWABLE_MESSAGE)

        observation = request.observation.strip()
        if request.decision == PaymentStatementDecision.OBSERVE:
            if not observation:
                raise BadRequestException(OBSERVATION_REQUIRED_MESSAGE, "observation")
            statement.status = PaymentStatementStatus.OBSERVED.value
        else:
            statement.status = PaymentStatementStatus.APPROVED.value

        statement.observation = observation or None
        statement.reviewed_at = now
        statement.reviewed_by = principal.name
        saved = await self.save_payment_statement_repository.execute(statement)
        return build_payment_statement_schema(saved, project_info)
