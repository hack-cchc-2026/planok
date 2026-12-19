from decimal import ROUND_HALF_UP, Decimal

from src.shared.constants.payment_constants import AMOUNT_QUANTUM


def to_decimal(value: float | int | str | Decimal | None) -> Decimal:
    """Pasa un número a Decimal sin arrastrar el error binario del float (vía su texto). None vale 0."""
    if value is None:
        return Decimal(0)
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def round_amount(value: Decimal) -> Decimal:
    """Monto a 2 decimales (centésimas de UF), redondeo comercial, sin -0.00."""
    rounded = value.quantize(AMOUNT_QUANTUM, rounding=ROUND_HALF_UP)
    return rounded if rounded != 0 else Decimal("0.00")


def to_clp(amount: Decimal, uf_value: Decimal) -> int:
    """Convierte UF a pesos enteros con el valor UF dado (redondeo comercial)."""
    return int((amount * uf_value).quantize(Decimal(1), rounding=ROUND_HALF_UP))
