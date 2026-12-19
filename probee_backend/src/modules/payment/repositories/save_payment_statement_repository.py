from sqlalchemy import inspect
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.payment.models.payment_statement_line_model import PaymentStatementLine
from src.modules.payment.models.payment_statement_model import PaymentStatement


class SavePaymentStatementRepository:
    """Guarda un estado de pago. Con `lines`, reemplaza todas sus líneas."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(
        self,
        statement: PaymentStatement,
        lines: list[PaymentStatementLine] | None = None,
    ) -> PaymentStatement:
        if lines is not None:
            if inspect(statement).persistent:
                # Las líneas viejas se borran antes de insertar las nuevas: comparten llave.
                statement.lines.clear()
                await self.session.flush()
                statement.lines.extend(lines)
            else:
                statement.lines = lines
        self.session.add(statement)
        await self.session.commit()
        await self.session.refresh(statement, attribute_names=["lines"])
        return statement
