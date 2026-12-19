from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, ForeignKeyConstraint, Integer, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base_model import BaseModel


class PlanSheet(BaseModel):
    """Lámina de planta: una imagen y los pisos que cubre (por ejemplo, 2 a 14 en una planta tipo)."""

    __tablename__ = "plan_sheets"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "project_id"],
            ["projects.tenant_id", "projects.id"],
            name="fk_plan_sheets_project",
            ondelete="CASCADE",
        ),
    )

    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), primary_key=True)
    project_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    code: Mapped[str | None] = mapped_column(String(30), nullable=True)
    # Pisos que cubre; vacía = una sola planta sin piso (todo el proyecto).
    levels: Mapped[list] = mapped_column(JSONB, default=list)
    # Recintos leídos de un DXF que la persona aún no confirma: [{name, floorPlan}].
    proposed_zones: Mapped[list] = mapped_column(JSONB, default=list)
    # Encuadre del DXF [min_x, min_y, max_x, max_y]: las capas DXF se dibujan con él para calzar sobre la planta.
    frame: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    image_file_id: Mapped[str] = mapped_column(ForeignKey("stored_files.id"))
    source_file_id: Mapped[str | None] = mapped_column(ForeignKey("stored_files.id", ondelete="SET NULL"), nullable=True)
    source_page: Mapped[int | None] = mapped_column(Integer, nullable=True)
    width: Mapped[int] = mapped_column(Integer)
    height: Mapped[int] = mapped_column(Integer)
    position: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
