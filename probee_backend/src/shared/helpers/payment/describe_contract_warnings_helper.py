from src.shared.helpers.payment.calculate_payment_statement_totals_helper import UF_CURRENCY, ContractFigures


def describe_contract_warnings(contract: ContractFigures) -> list[str]:
    """Avisos por datos del contrato que faltan (cuentan como 0 en los totales)."""
    warnings: list[str] = []
    missing = [
        label
        for label, value in (
            ("gastos generales", contract.overhead_pct),
            ("utilidades", contract.profit_pct),
            ("retención", contract.retention_pct),
            ("IVA", contract.vat_pct),
        )
        if not value
    ]
    if missing:
        verb = "se calcula" if len(missing) == 1 else "se calculan"
        warnings.append(f"El contrato no indica {', '.join(missing)}: {verb} en 0 %")
    if contract.currency == UF_CURRENCY and not contract.uf_value:
        warnings.append("El contrato no indica el valor de la UF: los totales no se muestran en pesos")
    return warnings
