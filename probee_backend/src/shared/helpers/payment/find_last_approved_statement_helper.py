from src.modules.payment.models.payment_statement_model import PaymentStatement
from src.shared.enums.payment_statement_status_enum import PaymentStatementStatus


def find_last_approved_statement(
    statements: list[PaymentStatement],
    before_number: int | None = None,
) -> PaymentStatement | None:
    """El último estado de pago aprobado (antes del número dado, si se indica)."""
    approved = [
        statement
        for statement in statements
        if statement.status == PaymentStatementStatus.APPROVED.value
        and (before_number is None or statement.number < before_number)
    ]
    return max(approved, key=lambda statement: statement.number, default=None)
