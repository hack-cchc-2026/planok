from datetime import date, datetime
from decimal import Decimal
from typing import Annotated

from pydantic import Field, PlainSerializer

from src.shared.constants.payment_constants import MAX_REVIEW_COMMENT_LENGTH
from src.shared.enums.payment_mode_enum import PaymentMode
from src.shared.enums.payment_statement_status_enum import PaymentStatementStatus
from src.shared.schemas.api_schema import ApiSchema

# Se calcula con Decimal y se entrega como número en JSON.
Amount = Annotated[Decimal, PlainSerializer(float, return_type=float, when_used="json")]


class PaymentStatementLineSchema(ApiSchema):
    """Una partida de pago a la fecha de corte. Montos en la moneda del contrato (UF)."""

    work_item_id: str
    edt_code: str | None = None
    chapter: str | None = None
    name: str
    # Piso de la partida (para filtrar), como lo trae la Gantt.
    level: int | None = None
    weight_bp: int
    contracted_amount: Amount
    # Lo que declara la constructora (Carta Gantt, editable en el borrador) y lo que Probee verificó.
    declared_pct: Amount | None = None
    verified_pct: Amount
    accumulated_amount: Amount
    previous_amount: Amount
    period_amount: Amount
    # "Por verificar": avance declarado que aún no tiene evidencia aprobada, en monto.
    pending_amount: Amount
    # Evidencias aprobadas (hasta la fecha de corte) que respaldan la partida.
    evidence_ids: list[str] = []


class PaymentStatementTotalsSchema(ApiSchema):
    contracted_direct_cost: Amount
    declared_direct_cost: Amount
    verified_direct_cost: Amount
    pending_direct_cost: Amount
    previous_direct_cost: Amount
    period_direct_cost: Amount
    overhead: Amount
    profit: Amount
    net: Amount
    retention: Amount
    vat: Amount
    total_to_pay: Amount
    verified_pct: Amount
    declared_pct: Amount


class PaymentStatementClpTotalsSchema(ApiSchema):
    """Los totales del período en pesos enteros, con el valor UF del estado de pago."""

    period_direct_cost: int
    overhead: int
    profit: int
    net: int
    retention: int
    vat: int
    total_to_pay: int


class PaymentStatementSummarySchema(ApiSchema):
    id: str
    number: int
    cutoff_date: date
    status: PaymentStatementStatus
    payment_mode: PaymentMode
    currency: str | None = None
    totals: PaymentStatementTotalsSchema
    # Vacío si el contrato está en UF y no indica su valor.
    totals_clp: PaymentStatementClpTotalsSchema | None = None
    prepared_at: datetime
    prepared_by: str
    # Empresa de cada persona, como era en ese momento.
    prepared_by_company: str | None = None
    submitted_at: datetime | None = None
    submitted_by: str | None = None
    submitted_by_company: str | None = None
    reviewed_at: datetime | None = None
    reviewed_by: str | None = None
    reviewed_by_company: str | None = None
    review_comment: str | None = None


class PaymentStatementSchema(PaymentStatementSummarySchema):
    project_id: str
    project_name: str
    owner_name: str | None = None
    contractor_name: str | None = None
    contract_mode: str | None = None
    uf_value: Amount | None = None
    overhead_pct: Amount
    profit_pct: Amount
    retention_pct: Amount
    vat_pct: Amount
    warnings: list[str] = []
    lines: list[PaymentStatementLineSchema]


class CreatePaymentStatementSchema(ApiSchema):
    # Sin fecha, se usa la fecha de trabajo del proyecto (su fecha de corte o la de hoy).
    cutoff_date: date | None = None


class UpdateDeclaredProgressSchema(ApiSchema):
    """El avance que declara la constructora en una línea del borrador (0 a 100)."""

    declared_pct: Decimal = Field(ge=0, le=100, decimal_places=2)


class ObservePaymentStatementSchema(ApiSchema):
    comment: str = Field(min_length=1, max_length=MAX_REVIEW_COMMENT_LENGTH)
