from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, ForeignKeyConstraint, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base_model import BaseModel


class CriteriaProposal(BaseModel):
    """Criterio de revisión propuesto para una partida existente, desde una especialidad, un plano o la memoria."""

    __tablename__ = "criteria_proposals"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "project_id", "work_item_id"],
            ["work_items.tenant_id", "work_items.project_id", "work_items.id"],
            name="fk_criteria_proposals_work_item",
            ondelete="CASCADE",
        ),
    )

    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), primary_key=True)
    project_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    work_item_id: Mapped[str] = mapped_column(String(50))
    # Piso de la partida, copiado para filtrar sin unir tablas.
    level: Mapped[int | None] = mapped_column(Integer, nullable=True)
    # Lámina desde la que se propuso; sin lámina: documento de referencia o memoria.
    sheet_id: Mapped[str | None] = mapped_column(String(50), nullable=True)
    text: Mapped[str] = mapped_column(String(300))
    discipline: Mapped[str] = mapped_column(String(20))
    # capa, documento o memoria; source_ref dice cuál ("ELE-01 · EL-TABL", "ELE-02", "Ficha · memoria eléctrica").
    source_kind: Mapped[str] = mapped_column(String(20))
    source_ref: Mapped[str] = mapped_column(String(120))
    method: Mapped[str] = mapped_column(String(10))
    # Orden dentro de una misma propuesta (las reglas van de tableros a notas, como el plano).
    position: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    status: Mapped[str] = mapped_column(String(12), default="propuesto", server_default="propuesto")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_by: Mapped[str] = mapped_column(String(80))
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reviewed_by: Mapped[str | None] = mapped_column(String(80), nullable=True)
