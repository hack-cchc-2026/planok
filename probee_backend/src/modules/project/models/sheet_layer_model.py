from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, ForeignKeyConstraint, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base_model import BaseModel


class SheetLayer(BaseModel):
    """Capa de especialidad (eléctrica, sanitaria, estructura) superpuesta a una lámina, con el mismo encuadre."""

    __tablename__ = "sheet_layers"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "project_id", "sheet_id"],
            ["plan_sheets.tenant_id", "plan_sheets.project_id", "plan_sheets.id"],
            name="fk_sheet_layers_sheet",
            ondelete="CASCADE",
        ),
    )

    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), primary_key=True)
    project_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    sheet_id: Mapped[str] = mapped_column(String(50))
    name: Mapped[str] = mapped_column(String(100))
    discipline: Mapped[str] = mapped_column(String(20))
    image_file_id: Mapped[str] = mapped_column(ForeignKey("stored_files.id"))
    source_file_id: Mapped[str | None] = mapped_column(ForeignKey("stored_files.id", ondelete="SET NULL"), nullable=True)
    source_page: Mapped[int | None] = mapped_column(Integer, nullable=True)
    width: Mapped[int] = mapped_column(Integer)
    height: Mapped[int] = mapped_column(Integer)
    position: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
