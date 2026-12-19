from src.shared.constants.payment_constants import AMOUNT_DECIMALS


def round_amount(value: float) -> float:
    """Redondea un monto a 2 decimales (centésimas de UF) sin arrastrar el -0.0."""
    rounded = round(value, AMOUNT_DECIMALS)
    return 0.0 if rounded == 0 else rounded
