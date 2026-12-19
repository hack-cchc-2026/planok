from datetime import date

from src.shared.enums.payment_mode_enum import PaymentMode
from src.shared.helpers.payment.calculate_verified_progress_helper import calculate_verified_progress
from src.shared.helpers.payment.round_amount_helper import round_amount
from src.shared.helpers.payment.sort_by_edt_code_helper import edt_sort_key
from src.shared.helpers.rules.group_evidences_by_work_item_helper import group_evidences_by_work_item
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.payment_statement_schemas import PaymentStatementLineSchema
from src.shared.schemas.work_item_schema import WorkItemSchema


def build_payment_statement_lines(
    work_items: list[WorkItemSchema],
    amounts: dict[str, float],
    evidences: list[EvidenceSchema],
    cutoff_date: date,
    payment_mode: PaymentMode,
    previous_accumulated: dict[str, float],
) -> list[PaymentStatementLineSchema]:
    """Una línea por partida con monto: se paga lo verificado; lo declarado sin verificar queda pendiente.

    `previous_accumulated` es el monto acumulado de cada partida en el último estado de pago aprobado.
    """
    evidences_by_item = group_evidences_by_work_item(evidences)
    lines: list[PaymentStatementLineSchema] = []

    for work_item in sorted(work_items, key=edt_sort_key):
        if work_item.id not in amounts:
            continue

        contracted = amounts[work_item.id]
        progress = calculate_verified_progress(
            evidences_by_item.get(work_item.id, []),
            cutoff_date,
            payment_mode,
        )
        accumulated = round_amount(contracted * progress.pct / 100)
        previous = round_amount(previous_accumulated.get(work_item.id, 0.0))
        declared_pct = work_item.declared_pct
        pending = round_amount(max(0.0, contracted * ((declared_pct or 0.0) - progress.pct) / 100))

        lines.append(
            PaymentStatementLineSchema(
                work_item_id=work_item.id,
                edt_code=work_item.edt_code,
                chapter=work_item.chapter,
                name=work_item.name,
                level=work_item.level,
                weight_bp=work_item.weight_bp,
                contracted_amount=contracted,
                declared_pct=declared_pct,
                verified_pct=progress.pct,
                accumulated_amount=accumulated,
                previous_amount=previous,
                period_amount=round_amount(accumulated - previous),
                pending_amount=pending,
                evidence_ids=progress.evidence_ids,
            )
        )

    return lines
