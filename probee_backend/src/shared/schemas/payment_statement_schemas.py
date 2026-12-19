from datetime import date, datetime

from pydantic import Field

from src.shared.constants.payment_constants import MAX_OBSERVATION_LENGTH
from src.shared.enums.payment_mode_enum import PaymentMode
from src.shared.enums.payment_statement_decision_enum import PaymentStatementDecision
from src.shared.enums.payment_statement_status_enum import PaymentStatementStatus
from src.shared.schemas.api_schema import ApiSchema


class PaymentStatementLineSchema(ApiSchema):
    """Una partida de pago a la fecha de corte. Montos en la moneda del contrato."""

    work_item_id: str
    edt_code: str | None = None
    chapter: str | None = None
    name: str
    level: int | None = None
    weight_bp: int
    contracted_amount: float
    # Lo que declara la constructora (Carta Gantt) y lo que Probee verificó con evidencias.
    declared_pct: float | None = None
    verified_pct: float
    accumulated_amount: float
    previous_amount: float
    period_amount: float
    # Avance declarado que aún no tiene evidencia verificada, en monto.
    pending_amount: float
    evidence_ids: list[str] = []


class PaymentStatementTotalsSchema(ApiSchema):
    contracted_direct_cost: float
    declared_direct_cost: float
    verified_direct_cost: float
    pending_direct_cost: float
    previous_direct_cost: float
    period_direct_cost: float
    overhead: float
    profit: float
    net: float
    retention: float
    vat: float
    total_to_pay: float
    verified_pct: float
    declared_pct: float
    # Total a pagar en pesos con el valor UF del contrato (solo si la moneda es UF y hay valor).
    total_to_pay_clp: int | None = None


class PaymentStatementSummarySchema(ApiSchema):
    id: str
    number: int
    cutoff_date: date
    status: PaymentStatementStatus
    payment_mode: PaymentMode
    currency: str | None = None
    totals: PaymentStatementTotalsSchema
    created_at: datetime
    created_by: str
    submitted_at: datetime | None = None
    submitted_by: str | None = None
    reviewed_at: datetime | None = None
    reviewed_by: str | None = None
    observation: str | None = None


class PaymentStatementSchema(PaymentStatementSummarySchema):
    project_id: str
    project_name: str
    owner_name: str | None = None
    contractor_name: str | None = None
    uf_value: float | None = None
    overhead_pct: float
    profit_pct: float
    retention_pct: float
    vat_pct: float
    warnings: list[str] = []
    lines: list[PaymentStatementLineSchema]


class CreatePaymentStatementSchema(ApiSchema):
    # Sin fecha, se usa la fecha de trabajo del proyecto (su fecha de corte o la de hoy).
    cutoff_date: date | None = None


class ReviewPaymentStatementSchema(ApiSchema):
    decision: PaymentStatementDecision
    observation: str = Field(default="", max_length=MAX_OBSERVATION_LENGTH)
