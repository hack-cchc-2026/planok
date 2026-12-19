from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.payment.repositories.delete_payment_statement_repository import (
    DeletePaymentStatementRepository,
)
from src.modules.payment.repositories.find_payment_statement_repository import (
    FindPaymentStatementRepository,
)
from src.modules.payment.services.find_payment_project_service import (
    FindPaymentProjectService,
)
from src.shared.constants.payment_constants import (
    PAYMENT_STATEMENT_NOT_FOUND_MESSAGE,
    STATEMENT_NOT_EDITABLE_MESSAGE,
)
from src.shared.enums.payment_statement_status_enum import PaymentStatementStatus
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

DELETABLE_STATUSES = {PaymentStatementStatus.DRAFT.value, PaymentStatementStatus.OBSERVED.value}


class DeletePaymentStatementService:
    """Elimina un estado de pago en borrador u observado. Los enviados y aprobados quedan."""

    def __init__(
        self,
        find_payment_project_service: FindPaymentProjectService,
        find_payment_statement_repository: FindPaymentStatementRepository,
        delete_payment_statement_repository: DeletePaymentStatementRepository,
    ):
        self.find_payment_project_service = find_payment_project_service
        self.find_payment_statement_repository = find_payment_statement_repository
        self.delete_payment_statement_repository = delete_payment_statement_repository

    async def execute(self, principal: TenantPrincipalSchema, project_id: str, statement_id: str) -> None:
        await self.find_payment_project_service.execute(principal.tenant_id, project_id, for_change=True)
        statement = await self.find_payment_statement_repository.execute(principal.tenant_id, project_id, statement_id)
        if statement is None:
            raise NotFoundException(PAYMENT_STATEMENT_NOT_FOUND_MESSAGE)
        if statement.status not in DELETABLE_STATUSES:
            raise ConflictException(STATEMENT_NOT_EDITABLE_MESSAGE)
        await self.delete_payment_statement_repository.execute(statement)
