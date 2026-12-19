from datetime import date

from sqlalchemy import Date, Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base_model import BaseModel


class Project(BaseModel):
    __tablename__ = "projects"

    tenant_id: Mapped[str] = mapped_column(
        ForeignKey("tenants.id", ondelete="CASCADE"),
        primary_key=True,
    )
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    simulated_today: Mapped[date] = mapped_column(Date)
    geofence_lat: Mapped[float] = mapped_column(Float)
    geofence_lon: Mapped[float] = mapped_column(Float)
    geofence_radius_m: Mapped[float] = mapped_column(Float)
