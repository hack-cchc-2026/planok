from datetime import date

from sqlalchemy import Date, Float, ForeignKey, ForeignKeyConstraint, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base_model import BaseModel


class WorkItem(BaseModel):
    __tablename__ = "work_items"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "project_id", "zone_id"],
            ["zones.tenant_id", "zones.project_id", "zones.id"],
            name="fk_work_items_zone",
            ondelete="CASCADE",
        ),
    )

    tenant_id: Mapped[str] = mapped_column(
        ForeignKey("tenants.id", ondelete="CASCADE"),
        primary_key=True,
    )
    project_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    # Recinto del plano; las partidas importadas sin plano dibujado no tienen recinto.
    zone_id: Mapped[str | None] = mapped_column(String(50), index=True, nullable=True)
    name: Mapped[str] = mapped_column(String(200))
    # Peso en centésimas de punto: 10.000 equivale al 100% de la obra.
    weight_bp: Mapped[int] = mapped_column(Integer)
    planned_date: Mapped[date] = mapped_column(Date)
    criteria: Mapped[list] = mapped_column(JSONB)
    edt_code: Mapped[str | None] = mapped_column(String(30), nullable=True)
    chapter: Mapped[str | None] = mapped_column(String(200), nullable=True)
    # Piso de la partida (negativo en subterráneos); sin piso es una partida global del proyecto.
    level: Mapped[int | None] = mapped_column(Integer, nullable=True)
    planned_start: Mapped[date | None] = mapped_column(Date, nullable=True)
    # Avance declarado en la Gantt a la fecha de corte (dato informativo; el avance real sale de evidencias).
    declared_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    # pago: suma al avance con su peso; control: hito o actividad sin presupuesto, peso 0.
    kind: Mapped[str] = mapped_column(String(10), default="pago", server_default="pago")
    source: Mapped[str | None] = mapped_column(String(200), nullable=True)
    # Origen de cada criterio aceptado desde una propuesta: {texto del criterio: "ELE-01 · EL-TABL"}.
    criteria_sources: Mapped[dict] = mapped_column(JSONB, default=dict, server_default="{}")
