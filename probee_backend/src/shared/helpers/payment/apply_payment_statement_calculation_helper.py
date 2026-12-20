from src.modules.payment.models.payment_statement_model import PaymentStatement
from src.shared.helpers.payment.calculate_payment_statement_totals_helper import ContractFigures
from src.shared.schemas.payment_statement_schemas import (
    PaymentStatementClpTotalsSchema,
    PaymentStatementTotalsSchema,
)

STORED_TOTALS = tuple(field for field in PaymentStatementTotalsSchema.model_fields if not field.endswith("_pct"))


def apply_payment_statement_calculation(
    statement: PaymentStatement,
    contract: ContractFigures,
    totals: PaymentStatementTotalsSchema,
    totals_clp: PaymentStatementClpTotalsSchema | None,
    warnings: list[str],
) -> None:
    """Copia al estado de pago las cifras del contrato que usó, sus totales en UF y en pesos y sus avisos."""
    statement.currency = contract.currency
    statement.uf_value = contract.uf_value
    statement.overhead_pct = contract.overhead_pct
    statement.profit_pct = contract.profit_pct
    statement.retention_pct = contract.retention_pct
    statement.vat_pct = contract.vat_pct
    for field in STORED_TOTALS:
        setattr(statement, field, getattr(totals, field))
    for field in PaymentStatementClpTotalsSchema.model_fields:
        setattr(statement, f"{field}_clp", getattr(totals_clp, field) if totals_clp else None)
    statement.warnings = warnings
