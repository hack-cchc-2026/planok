from sqlalchemy import Float, ForeignKey, ForeignKeyConstraint, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base_model import BaseModel


class BudgetItem(BaseModel):
    """Ítem del presupuesto con cantidad, precio unitario y total, y la celda de donde salió."""

    __tablename__ = "budget_items"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "project_id", "chapter_id"],
            ["budget_chapters.tenant_id", "budget_chapters.project_id", "budget_chapters.id"],
            name="fk_budget_items_chapter",
            ondelete="CASCADE",
        ),
    )

    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), primary_key=True)
    project_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    chapter_id: Mapped[str] = mapped_column(String(50))
    code: Mapped[str] = mapped_column(String(30))
    description: Mapped[str] = mapped_column(String(500))
    unit: Mapped[str | None] = mapped_column(String(20), nullable=True)
    quantity: Mapped[float | None] = mapped_column(Float, nullable=True)
    unit_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    total: Mapped[float] = mapped_column(Float)
    source: Mapped[str] = mapped_column(String(200))
    position: Mapped[int] = mapped_column(Integer)
