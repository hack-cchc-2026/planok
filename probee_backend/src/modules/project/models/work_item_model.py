from datetime import date

from sqlalchemy import Date, ForeignKey, ForeignKeyConstraint, Integer, String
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
    zone_id: Mapped[str] = mapped_column(String(50), index=True)
    name: Mapped[str] = mapped_column(String(200))
    # Peso en centésimas de punto: 10.000 equivale al 100% de la obra.
    weight_bp: Mapped[int] = mapped_column(Integer)
    planned_date: Mapped[date] = mapped_column(Date)
    criteria: Mapped[list] = mapped_column(JSONB)
