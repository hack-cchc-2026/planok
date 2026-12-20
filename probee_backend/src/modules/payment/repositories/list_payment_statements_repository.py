from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.payment.models.payment_statement_model import PaymentStatement


class ListPaymentStatementsRepository:
    """Estados de pago del proyecto, del más reciente al más antiguo."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, tenant_id: str, project_id: str) -> list[PaymentStatement]:
        result = await self.session.execute(
            select(PaymentStatement)
            .where(PaymentStatement.tenant_id == tenant_id, PaymentStatement.project_id == project_id)
            .order_by(PaymentStatement.number.desc())
        )
        return list(result.scalars().all())
