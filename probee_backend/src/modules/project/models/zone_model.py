from sqlalchemy import ForeignKey, ForeignKeyConstraint, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base_model import BaseModel


class Zone(BaseModel):
    __tablename__ = "zones"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "project_id"],
            ["projects.tenant_id", "projects.id"],
            name="fk_zones_project",
            ondelete="CASCADE",
        ),
        ForeignKeyConstraint(
            ["tenant_id", "project_id", "sheet_id"],
            ["plan_sheets.tenant_id", "plan_sheets.project_id", "plan_sheets.id"],
            name="fk_zones_sheet",
        ),
    )

    tenant_id: Mapped[str] = mapped_column(
        ForeignKey("tenants.id", ondelete="CASCADE"),
        primary_key=True,
    )
    project_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    # Rectángulo en porcentaje de la lámina (o del dibujo del auditorio, que no tiene lámina).
    floor_plan: Mapped[dict] = mapped_column(JSONB)
    sheet_id: Mapped[str | None] = mapped_column(String(50), nullable=True)
