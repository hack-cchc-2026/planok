from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.payment.models.payment_statement_model import PaymentStatement


class FindPaymentStatementRepository:
    """Busca un estado de pago por su número correlativo dentro del proyecto."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, project_id: str, number: int) -> PaymentStatement | None:
        result = await self.session.execute(
            select(PaymentStatement).where(
                PaymentStatement.tenant_id == tenant_id,
                PaymentStatement.project_id == project_id,
                PaymentStatement.number == number,
            )
        )
        return result.scalar_one_or_none()
