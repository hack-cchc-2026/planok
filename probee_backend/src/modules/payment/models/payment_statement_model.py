from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, ForeignKeyConstraint, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.base_model import BaseModel
from src.modules.payment.models.payment_statement_line_model import PaymentStatementLine


class PaymentStatement(BaseModel):
    """Estado de pago de un proyecto a una fecha de corte. Guarda las cifras del contrato que usó."""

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
    uf_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    overhead_pct: Mapped[float] = mapped_column(Float, default=0)
    profit_pct: Mapped[float] = mapped_column(Float, default=0)
    retention_pct: Mapped[float] = mapped_column(Float, default=0)
    vat_pct: Mapped[float] = mapped_column(Float, default=0)
    totals: Mapped[dict] = mapped_column(JSONB)
    warnings: Mapped[list] = mapped_column(JSONB, default=list)
    observation: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_by: Mapped[str] = mapped_column(String(80))
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    submitted_by: Mapped[str | None] = mapped_column(String(80), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reviewed_by: Mapped[str | None] = mapped_column(String(80), nullable=True)

    lines: Mapped[list[PaymentStatementLine]] = relationship(
        order_by=PaymentStatementLine.position,
        lazy="selectin",
        cascade="all, delete-orphan",
    )
