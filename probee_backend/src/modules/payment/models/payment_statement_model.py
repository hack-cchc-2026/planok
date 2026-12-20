from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import BigInteger, Date, DateTime, ForeignKey, ForeignKeyConstraint, Integer, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.base_model import BaseModel
from src.modules.payment.models.payment_statement_line_model import PaymentStatementLine

AMOUNT = Numeric(16, 2)
PCT = Numeric(6, 3)


class PaymentStatement(BaseModel):
    """Estado de pago de un proyecto a una fecha de corte. Guarda las cifras del contrato que usó y
    sus totales en UF (o la moneda del contrato) y en pesos."""

    __tablename__ = "payment_statements"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "project_id"],
            ["projects.tenant_id", "projects.id"],
            name="fk_payment_statements_project",
            ondelete="CASCADE",
        ),
    )

    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), primary_key=True)
    project_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    number: Mapped[int] = mapped_column(Integer)
    cutoff_date: Mapped[date] = mapped_column(Date)
    status: Mapped[str] = mapped_column(String(20))
    payment_mode: Mapped[str] = mapped_column(String(10))
    currency: Mapped[str | None] = mapped_column(String(10), nullable=True)
    uf_value: Mapped[Decimal | None] = mapped_column(Numeric(14, 2), nullable=True)
    overhead_pct: Mapped[Decimal] = mapped_column(PCT, default=Decimal(0))
    profit_pct: Mapped[Decimal] = mapped_column(PCT, default=Decimal(0))
    retention_pct: Mapped[Decimal] = mapped_column(PCT, default=Decimal(0))
    vat_pct: Mapped[Decimal] = mapped_column(PCT, default=Decimal(0))
    contracted_direct_cost: Mapped[Decimal] = mapped_column(AMOUNT)
    declared_direct_cost: Mapped[Decimal] = mapped_column(AMOUNT)
    verified_direct_cost: Mapped[Decimal] = mapped_column(AMOUNT)
    pending_direct_cost: Mapped[Decimal] = mapped_column(AMOUNT)
    previous_direct_cost: Mapped[Decimal] = mapped_column(AMOUNT)
    period_direct_cost: Mapped[Decimal] = mapped_column(AMOUNT)
    overhead: Mapped[Decimal] = mapped_column(AMOUNT)
    profit: Mapped[Decimal] = mapped_column(AMOUNT)
    net: Mapped[Decimal] = mapped_column(AMOUNT)
    retention: Mapped[Decimal] = mapped_column(AMOUNT)
    vat: Mapped[Decimal] = mapped_column(AMOUNT)
    total_to_pay: Mapped[Decimal] = mapped_column(AMOUNT)
    period_direct_cost_clp: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    overhead_clp: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    profit_clp: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    net_clp: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    retention_clp: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    vat_clp: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    total_to_pay_clp: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    warnings: Mapped[list] = mapped_column(JSONB, default=list)
    review_comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    prepared_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    prepared_by: Mapped[str] = mapped_column(String(80))
    prepared_by_company: Mapped[str | None] = mapped_column(String(120), nullable=True, default=None)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    submitted_by: Mapped[str | None] = mapped_column(String(80), nullable=True)
    submitted_by_company: Mapped[str | None] = mapped_column(String(120), nullable=True, default=None)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reviewed_by: Mapped[str | None] = mapped_column(String(80), nullable=True)
    reviewed_by_company: Mapped[str | None] = mapped_column(String(120), nullable=True, default=None)

    lines: Mapped[list[PaymentStatementLine]] = relationship(
        order_by=PaymentStatementLine.position,
        lazy="selectin",
        cascade="all, delete-orphan",
    )
