from dataclasses import dataclass, field

from src.shared.enums.work_item_kind_enum import WorkItemKind
from src.shared.helpers.imports.allocate_largest_remainder_helper import allocate_largest_remainder
from src.shared.schemas.work_item_schema import WorkItemSchema

CENTS = 100


@dataclass(frozen=True)
class BudgetChapterCost:
    code: str
    name: str
    direct_cost: float


@dataclass
class WorkItemAmounts:
    amounts: dict[str, float] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)


def _chapter_code(work_item: WorkItemSchema) -> str | None:
    return work_item.edt_code.split(".")[0] if work_item.edt_code else None


def _split(total: float, work_items: list[WorkItemSchema]) -> dict[str, float]:
    """Reparte un monto por peso, en centésimas que suman exactamente el monto."""
    cents = allocate_largest_remainder([item.weight_bp for item in work_items], round(total * CENTS))
    return {item.id: value / CENTS for item, value in zip(work_items, cents, strict=True)}


def allocate_work_item_amounts(
    work_items: list[WorkItemSchema],
    chapters: list[BudgetChapterCost],
) -> WorkItemAmounts:
    """Monto contratado (costo directo) de cada partida de pago.

    El peso de una partida es el costo de su capítulo repartido por duración (bloque 2), así que el
    costo directo del capítulo se reparte entre sus partidas según su peso. Si alguna partida no
    calza con un capítulo del presupuesto, todo el costo directo se reparte por peso entre todas.
    """
    payable = [item for item in work_items if item.kind == WorkItemKind.PAYMENT and item.weight_bp > 0]
    result = WorkItemAmounts()
    if not payable or not chapters:
        return result

    chapters_by_code = {chapter.code: chapter for chapter in chapters}
    if any(_chapter_code(item) not in chapters_by_code for item in payable):
        result.amounts = _split(sum(chapter.direct_cost for chapter in chapters), payable)
        result.warnings.append(
            "Hay partidas cuyo código no calza con un capítulo del presupuesto: "
            "el costo directo se repartió por peso entre todas las partidas"
        )
        return result

    for chapter in chapters:
        chapter_items = [item for item in payable if _chapter_code(item) == chapter.code]
        if not chapter_items:
            if chapter.direct_cost > 0:
                result.warnings.append(
                    f"El capítulo {chapter.code} {chapter.name} no tiene partidas: su costo no entra en el estado de pago"
                )
            continue
        result.amounts.update(_split(chapter.direct_cost, chapter_items))

    return result
