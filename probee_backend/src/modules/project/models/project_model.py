from datetime import date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base_model import BaseModel
from src.shared.enums.payment_mode_enum import PaymentMode
from src.shared.enums.project_status_enum import ProjectStatus


class Project(BaseModel):
    __tablename__ = "projects"

    tenant_id: Mapped[str] = mapped_column(
        ForeignKey("tenants.id", ondelete="CASCADE"),
        primary_key=True,
    )
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    status: Mapped[str] = mapped_column(String(20), default=ProjectStatus.DRAFT.value)
    # Fecha de corte opcional: sin ella, el proyecto trabaja con la fecha de hoy en Chile.
    cutoff_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    address: Mapped[str | None] = mapped_column(String(300), nullable=True)
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    # Datos del contrato (importados de la ficha y del presupuesto), todos opcionales.
    currency: Mapped[str | None] = mapped_column(String(10), nullable=True)
    uf_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    retention_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    vat_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    overhead_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    profit_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    owner_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    contractor_name: Mapped[str | None] = mapped_column(String(200), nullable=True)
    contract_mode: Mapped[str | None] = mapped_column(String(100), nullable=True)
    # hito: la partida se paga completa al verificarse; parcial: se paga el último porcentaje verificado.
    payment_mode: Mapped[str] = mapped_column(String(10), default=PaymentMode.MILESTONE.value, server_default="hito")
    geofence_lat: Mapped[float] = mapped_column(Float)
    geofence_lon: Mapped[float] = mapped_column(Float)
    geofence_radius_m: Mapped[float] = mapped_column(Float)
    # "address": ubicada desde la dirección; "manual": a mano. Sin valor, la obra no está ubicada (centro 0, 0).
    geofence_source: Mapped[str | None] = mapped_column(String(20), nullable=True)
    geofence_label: Mapped[str | None] = mapped_column(String(300), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
