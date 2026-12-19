from src.modules.payment.models.payment_statement_line_model import PaymentStatementLine
from src.shared.schemas.payment_statement_schemas import PaymentStatementLineSchema


def build_payment_statement_line_models(
    tenant_id: str,
    project_id: str,
    statement_id: str,
    lines: list[PaymentStatementLineSchema],
) -> list[PaymentStatementLine]:
    return [
        PaymentStatementLine(
            tenant_id=tenant_id,
            project_id=project_id,
            statement_id=statement_id,
            work_item_id=line.work_item_id,
            position=position,
            edt_code=line.edt_code,
            chapter=line.chapter,
            name=line.name,
            level=line.level,
            weight_bp=line.weight_bp,
            contracted_amount=line.contracted_amount,
            declared_pct=line.declared_pct,
            verified_pct=line.verified_pct,
            accumulated_amount=line.accumulated_amount,
            previous_amount=line.previous_amount,
            period_amount=line.period_amount,
            evidence_ids=line.evidence_ids,
        )
        for position, line in enumerate(lines)
    ]
