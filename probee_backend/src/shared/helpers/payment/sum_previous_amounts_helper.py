from decimal import Decimal

from src.modules.payment.models.payment_statement_model import PaymentStatement
from src.shared.enums.payment_statement_status_enum import PaymentStatementStatus


def sum_previous_amounts(statements: list[PaymentStatement], before_number: int | None = None) -> dict[str, Decimal]:
    """Lo pagado a cada partida en los estados de pago aprobados anteriores: la suma de sus montos
    del período (antes del número dado, si se indica)."""
    totals: dict[str, Decimal] = {}
    for statement in statements:
        if statement.status != PaymentStatementStatus.APPROVED.value:
            continue
        if before_number is not None and statement.number >= before_number:
            continue
        for line in statement.lines:
            totals[line.work_item_id] = totals.get(line.work_item_id, Decimal(0)) + line.period_amount
    return totals


def find_last_approved_statement(
    statements: list[PaymentStatement], before_number: int | None = None
) -> PaymentStatement | None:
    """El último estado de pago aprobado (antes del número dado, si se indica)."""
    approved = [
        statement
        for statement in statements
        if statement.status == PaymentStatementStatus.APPROVED.value
        and (before_number is None or statement.number < before_number)
    ]
    return max(approved, key=lambda statement: statement.number, default=None)
