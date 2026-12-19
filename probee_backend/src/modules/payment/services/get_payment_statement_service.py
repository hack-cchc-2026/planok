from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.payment.repositories.find_payment_statement_repository import (
    FindPaymentStatementRepository,
)
from src.modules.payment.services.find_payment_project_service import (
    FindPaymentProjectService,
)
from src.shared.constants.payment_constants import PAYMENT_STATEMENT_NOT_FOUND_MESSAGE
from src.shared.helpers.payment.build_payment_statement_schema_helper import (
    build_payment_statement_schema,
)
from src.shared.helpers.project.build_project_schema_helper import build_project_schema
from src.shared.schemas.payment_statement_schemas import PaymentStatementSchema


class GetPaymentStatementService:
    def __init__(
        self,
        find_payment_project_service: FindPaymentProjectService,
        find_payment_statement_repository: FindPaymentStatementRepository,
    ):
        self.find_payment_project_service = find_payment_project_service
        self.find_payment_statement_repository = find_payment_statement_repository

    async def execute(self, tenant_id: str, project_id: str, statement_id: str) -> PaymentStatementSchema:
        project = await self.find_payment_project_service.execute(tenant_id, project_id)
        statement = await self.find_payment_statement_repository.execute(tenant_id, project_id, statement_id)
        if statement is None:
            raise NotFoundException(PAYMENT_STATEMENT_NOT_FOUND_MESSAGE)
        return build_payment_statement_schema(statement, build_project_schema(project))
