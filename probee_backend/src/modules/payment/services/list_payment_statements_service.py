from src.modules.payment.repositories.list_payment_statements_repository import (
    ListPaymentStatementsRepository,
)
from src.modules.payment.services.find_payment_project_service import (
    FindPaymentProjectService,
)
from src.shared.helpers.payment.build_payment_statement_schema_helper import (
    build_payment_statement_summary_schema,
)
from src.shared.schemas.payment_statement_schemas import PaymentStatementSummarySchema


class ListPaymentStatementsService:
    def __init__(
        self,
        find_payment_project_service: FindPaymentProjectService,
        list_payment_statements_repository: ListPaymentStatementsRepository,
    ):
        self.find_payment_project_service = find_payment_project_service
        self.list_payment_statements_repository = list_payment_statements_repository

    async def execute(self, tenant_id: str, project_id: str) -> list[PaymentStatementSummarySchema]:
        await self.find_payment_project_service.execute(tenant_id, project_id)
        statements = await self.list_payment_statements_repository.execute(tenant_id, project_id)
        return [build_payment_statement_summary_schema(statement) for statement in statements]
