from src.modules.payment.models.payment_statement_line_model import PaymentStatementLine
from src.modules.payment.models.payment_statement_model import PaymentStatement
from src.shared.enums.payment_mode_enum import PaymentMode
from src.shared.enums.payment_statement_status_enum import PaymentStatementStatus
from src.shared.helpers.payment.round_amount_helper import round_amount
from src.shared.schemas.payment_statement_schemas import (
    PaymentStatementLineSchema,
    PaymentStatementSchema,
    PaymentStatementSummarySchema,
    PaymentStatementTotalsSchema,
)
from src.shared.schemas.project_schema import ProjectSchema


def build_payment_statement_line_schema(line: PaymentStatementLine) -> PaymentStatementLineSchema:
    pending = max(0.0, line.contracted_amount * ((line.declared_pct or 0.0) - line.verified_pct) / 100)
    return PaymentStatementLineSchema(
        work_item_id=line.work_item_id,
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
        pending_amount=round_amount(pending),
        evidence_ids=list(line.evidence_ids or []),
    )


def _summary_fields(statement: PaymentStatement) -> dict:
    return {
        "id": statement.id,
        "number": statement.number,
        "cutoff_date": statement.cutoff_date,
        "status": PaymentStatementStatus(statement.status),
        "payment_mode": PaymentMode(statement.payment_mode),
        "currency": statement.currency,
        "totals": PaymentStatementTotalsSchema.model_validate(statement.totals),
        "created_at": statement.created_at,
        "created_by": statement.created_by,
        "submitted_at": statement.submitted_at,
        "submitted_by": statement.submitted_by,
        "reviewed_at": statement.reviewed_at,
        "reviewed_by": statement.reviewed_by,
        "observation": statement.observation,
    }


def build_payment_statement_summary_schema(statement: PaymentStatement) -> PaymentStatementSummarySchema:
    return PaymentStatementSummarySchema(**_summary_fields(statement))


def build_payment_statement_schema(statement: PaymentStatement, project: ProjectSchema) -> PaymentStatementSchema:
    return PaymentStatementSchema(
        **_summary_fields(statement),
        project_id=project.id,
        project_name=project.name,
        owner_name=project.contract.owner_name,
        contractor_name=project.contract.contractor_name,
        uf_value=statement.uf_value,
        overhead_pct=statement.overhead_pct,
        profit_pct=statement.profit_pct,
        retention_pct=statement.retention_pct,
        vat_pct=statement.vat_pct,
        warnings=list(statement.warnings or []),
        lines=[build_payment_statement_line_schema(line) for line in statement.lines],
    )
