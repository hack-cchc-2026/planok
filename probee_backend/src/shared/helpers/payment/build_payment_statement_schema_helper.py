from src.modules.payment.models.payment_statement_line_model import PaymentStatementLine
from src.modules.payment.models.payment_statement_model import PaymentStatement
from src.shared.enums.payment_mode_enum import PaymentMode
from src.shared.enums.payment_statement_status_enum import PaymentStatementStatus
from src.shared.helpers.payment.build_payment_statement_lines_helper import calculate_pending_amount
from src.shared.helpers.payment.calculate_payment_statement_totals_helper import percent_of
from src.shared.schemas.payment_statement_schemas import (
    PaymentStatementClpTotalsSchema,
    PaymentStatementLineSchema,
    PaymentStatementSchema,
    PaymentStatementSummarySchema,
    PaymentStatementTotalsSchema,
)
from src.shared.schemas.project_schema import ProjectSchema

TOTAL_FIELDS = tuple(PaymentStatementTotalsSchema.model_fields)
CLP_FIELDS = tuple(PaymentStatementClpTotalsSchema.model_fields)


def build_payment_statement_line_schema(line: PaymentStatementLine) -> PaymentStatementLineSchema:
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
        pending_amount=calculate_pending_amount(line.contracted_amount, line.declared_pct, line.verified_pct),
        evidence_ids=list(line.evidence_ids or []),
    )


def build_totals_schema(statement: PaymentStatement) -> PaymentStatementTotalsSchema:
    contracted = statement.contracted_direct_cost
    return PaymentStatementTotalsSchema(
        **{field: getattr(statement, field) for field in TOTAL_FIELDS if field not in ("verified_pct", "declared_pct")},
        verified_pct=percent_of(statement.verified_direct_cost, contracted),
        declared_pct=percent_of(statement.declared_direct_cost, contracted),
    )


def build_clp_totals_schema(statement: PaymentStatement) -> PaymentStatementClpTotalsSchema | None:
    values = {field: getattr(statement, f"{field}_clp") for field in CLP_FIELDS}
    if any(value is None for value in values.values()):
        return None
    return PaymentStatementClpTotalsSchema(**values)


def _summary_fields(statement: PaymentStatement) -> dict:
    return {
        "id": statement.id,
        "number": statement.number,
        "cutoff_date": statement.cutoff_date,
        "status": PaymentStatementStatus(statement.status),
        "payment_mode": PaymentMode(statement.payment_mode),
        "currency": statement.currency,
        "totals": build_totals_schema(statement),
        "totals_clp": build_clp_totals_schema(statement),
        "prepared_at": statement.prepared_at,
        "prepared_by": statement.prepared_by,
        "prepared_by_company": getattr(statement, "prepared_by_company", None),
        "submitted_at": statement.submitted_at,
        "submitted_by": statement.submitted_by,
        "submitted_by_company": getattr(statement, "submitted_by_company", None),
        "reviewed_at": statement.reviewed_at,
        "reviewed_by": statement.reviewed_by,
        "reviewed_by_company": getattr(statement, "reviewed_by_company", None),
        "review_comment": statement.review_comment,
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
        contract_mode=project.contract.contract_mode,
        uf_value=statement.uf_value,
        overhead_pct=statement.overhead_pct,
        profit_pct=statement.profit_pct,
        retention_pct=statement.retention_pct,
        vat_pct=statement.vat_pct,
        warnings=list(statement.warnings or []),
        lines=[build_payment_statement_line_schema(line) for line in statement.lines],
    )
