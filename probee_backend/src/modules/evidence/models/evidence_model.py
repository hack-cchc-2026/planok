from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, ForeignKeyConstraint, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.base_model import BaseModel
from src.modules.evidence.models.evidence_media_model import EvidenceMedia
from src.modules.evidence.models.evidence_photo_model import EvidencePhoto


class Evidence(BaseModel):
    __tablename__ = "evidences"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "project_id", "work_item_id"],
            ["work_items.tenant_id", "work_items.project_id", "work_items.id"],
            name="fk_evidences_work_item",
            ondelete="CASCADE",
        ),
    )

    tenant_id: Mapped[str] = mapped_column(
        ForeignKey("tenants.id", ondelete="CASCADE"),
        primary_key=True,
    )
    project_id: Mapped[str] = mapped_column(String(50), primary_key=True)
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    work_item_id: Mapped[str] = mapped_column(String(50), index=True)
    auditor: Mapped[str] = mapped_column(String(80))
    # Empresa de quien registró y de quien revisó, como era en ese momento.
    auditor_company: Mapped[str | None] = mapped_column(String(120), nullable=True, default=None)
    result: Mapped[str] = mapped_column(String(20))
    # Lo que declaró el auditor, solo si quien revisó confirmó con otro resultado.
    declared_result: Mapped[str | None] = mapped_column(String(20), nullable=True, default=None)
    criteria_met: Mapped[list] = mapped_column(JSONB)
    comment: Mapped[str] = mapped_column(String(200), default="")
    flags: Mapped[list] = mapped_column(JSONB)
    status: Mapped[str] = mapped_column(String(20), index=True)
    registered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    reviewed_by: Mapped[str | None] = mapped_column(String(80), nullable=True)
    reviewed_by_company: Mapped[str | None] = mapped_column(String(120), nullable=True, default=None)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    # Porcentaje de avance que registra el auditor cuando el proyecto se paga por avance parcial.
    # Avance de la partida que se ve ejecutado (0 a 100), en proyectos que pagan por avance parcial.
    progress_pct: Mapped[float | None] = mapped_column(Numeric(5, 2, asdecimal=False), nullable=True)

    photos: Mapped[list[EvidencePhoto]] = relationship(
        order_by=EvidencePhoto.position,
        lazy="selectin",
        cascade="all, delete-orphan",
    )
    media: Mapped[list[EvidenceMedia]] = relationship(
        order_by=EvidenceMedia.position,
        lazy="selectin",
        cascade="all, delete-orphan",
    )
