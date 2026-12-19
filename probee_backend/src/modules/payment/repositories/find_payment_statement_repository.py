from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.payment.models.payment_statement_model import PaymentStatement


class FindPaymentStatementRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, project_id: str, statement_id: str) -> PaymentStatement | None:
        result = await self.session.execute(
            select(PaymentStatement).where(
                PaymentStatement.tenant_id == tenant_id,
                PaymentStatement.project_id == project_id,
                PaymentStatement.id == statement_id,
            )
        )
        return result.scalar_one_or_none()
