from decimal import Decimal

from src.shared.enums.work_item_kind_enum import WorkItemKind
from src.shared.schemas.work_item_schema import WorkItemSchema

CENTS = 100
TOTAL_BP = 10_000


def is_payable(work_item: WorkItemSchema) -> bool:
    """Se pagan las partidas de pago con peso; las de control y las de peso 0 no."""
    return work_item.kind == WorkItemKind.PAYMENT and work_item.weight_bp > 0


def allocate_work_item_amounts(work_items: list[WorkItemSchema], direct_cost: Decimal) -> dict[str, Decimal]:
    """Monto contratado de cada partida pagable = costo directo total × weight_bp / 10.000.

    Se calcula en centésimas con enteros. Las centésimas que se pierden al truncar van a las partidas
    con mayor resto (en empate, la primera), así, cuando los pesos suman 10.000, los montos suman
    exactamente el costo directo y cada uno queda a menos de una centésima de la fórmula."""
    payable = [item for item in work_items if is_payable(item)]
    if not payable:
        return {}
    total_cents = int((direct_cost * CENTS).to_integral_value())
    exact = [total_cents * item.weight_bp for item in payable]
    cents = [value // TOTAL_BP for value in exact]
    expected = total_cents * sum(item.weight_bp for item in payable) // TOTAL_BP
    by_remainder = sorted(range(len(payable)), key=lambda index: (-(exact[index] % TOTAL_BP), index))
    for index in by_remainder[: max(expected - sum(cents), 0)]:
        cents[index] += 1
    return {item.id: Decimal(value) / CENTS for item, value in zip(payable, cents, strict=True)}
