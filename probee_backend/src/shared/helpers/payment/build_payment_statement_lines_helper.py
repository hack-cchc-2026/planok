from datetime import date
from decimal import Decimal

from src.shared.constants.payment_constants import FULL_PCT
from src.shared.enums.payment_mode_enum import PaymentMode
from src.shared.helpers.payment.calculate_verified_progress_helper import calculate_verified_progress
from src.shared.helpers.payment.money_helper import round_amount, to_decimal
from src.shared.helpers.payment.sort_by_edt_code_helper import edt_sort_key
from src.shared.helpers.rules.group_evidences_by_work_item_helper import group_evidences_by_work_item
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.payment_statement_schemas import PaymentStatementLineSchema
from src.shared.schemas.work_item_schema import WorkItemSchema

UNSET = object()


def calculate_pending_amount(contracted: Decimal, declared_pct: Decimal | None, verified_pct: Decimal) -> Decimal:
    """Por verificar: lo declarado que aún no se verifica, en monto (nunca negativo)."""
    gap = (declared_pct or Decimal(0)) - verified_pct
    return round_amount(max(Decimal(0), contracted * gap / FULL_PCT))


def build_payment_statement_lines(
    work_items: list[WorkItemSchema],
    amounts: dict[str, Decimal],
    evidences: list[EvidenceSchema],
    cutoff_date: date,
    payment_mode: PaymentMode,
    previous_amounts: dict[str, Decimal],
    declared_overrides: dict[str, Decimal | None] | None = None,
) -> list[PaymentStatementLineSchema]:
    """Una línea por partida pagable (las que tienen monto), en orden EDT. Se paga lo verificado.

    - acumulado = contratado × verificado %
    - anterior = lo pagado a la partida en los estados de pago aprobados antes (`previous_amounts`)
    - período = acumulado − anterior
    - por verificar = contratado × (declarado % − verificado %), si es positivo
    El declarado viene de la Carta Gantt, salvo que el borrador lo haya cambiado (`declared_overrides`).
    """
    overrides = declared_overrides or {}
    evidences_by_item = group_evidences_by_work_item(evidences)
    lines: list[PaymentStatementLineSchema] = []
    for work_item in sorted(work_items, key=edt_sort_key):
        if work_item.id not in amounts:
            continue
        contracted = amounts[work_item.id]
        progress = calculate_verified_progress(evidences_by_item.get(work_item.id, []), cutoff_date, payment_mode)
        declared = overrides.get(work_item.id, UNSET)
        if declared is UNSET:
            declared = to_decimal(work_item.declared_pct) if work_item.declared_pct is not None else None
        accumulated = round_amount(contracted * progress.pct / FULL_PCT)
        previous = round_amount(previous_amounts.get(work_item.id, Decimal(0)))
        lines.append(
            PaymentStatementLineSchema(
                work_item_id=work_item.id,
                edt_code=work_item.edt_code,
                chapter=work_item.chapter,
                name=work_item.name,
                level=work_item.level,
                weight_bp=work_item.weight_bp,
                contracted_amount=contracted,
                declared_pct=declared,
                verified_pct=progress.pct,
                accumulated_amount=accumulated,
                previous_amount=previous,
                period_amount=round_amount(accumulated - previous),
                pending_amount=calculate_pending_amount(contracted, declared, progress.pct),
                evidence_ids=progress.evidence_ids,
            )
        )
    return lines
