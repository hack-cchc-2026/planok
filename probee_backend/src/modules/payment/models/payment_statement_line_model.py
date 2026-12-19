from sqlalchemy import Float, ForeignKey, ForeignKeyConstraint, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base_model import BaseModel


class PaymentStatementLine(BaseModel):
    """Una partida de pago dentro de un estado de pago, con sus montos a la fecha de corte."""

    __tablename__ = "payment_statement_lines"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "project_id", "statement_id"],
            ["payment_statements.tenant_id", "payment_statements.project_id", "payment_statements.id"],
            name="fk_payment_statement_lines_statement",
            ondelete="CASCADE",
        ),
    )

    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), primary_key=True)
    project_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    statement_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    work_item_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    position: Mapped[int] = mapped_column(Integer)
    edt_code: Mapped[str | None] = mapped_column(String(30), nullable=True)
    chapter: Mapped[str | None] = mapped_column(String(200), nullable=True)
    name: Mapped[str] = mapped_column(String(200))
    level: Mapped[int | None] = mapped_column(Integer, nullable=True)
    weight_bp: Mapped[int] = mapped_column(Integer)
    contracted_amount: Mapped[float] = mapped_column(Float)
    declared_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    verified_pct: Mapped[float] = mapped_column(Float)
    accumulated_amount: Mapped[float] = mapped_column(Float)
    previous_amount: Mapped[float] = mapped_column(Float)
    period_amount: Mapped[float] = mapped_column(Float)
    evidence_ids: Mapped[list] = mapped_column(JSONB, default=list)
