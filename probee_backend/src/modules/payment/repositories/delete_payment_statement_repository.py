from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.payment.models.payment_statement_model import PaymentStatement


class DeletePaymentStatementRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, statement: PaymentStatement) -> None:
        await self.session.delete(statement)
        await self.session.commit()
