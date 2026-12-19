from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKeyConstraint, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base_model import BaseModel


class EvidencePhoto(BaseModel):
    __tablename__ = "evidence_photos"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "project_id", "evidence_id"],
            ["evidences.tenant_id", "evidences.project_id", "evidences.id"],
            name="fk_evidence_photos_evidence",
            ondelete="CASCADE",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[str] = mapped_column(String(36), index=True)
    project_id: Mapped[str] = mapped_column(String(50))
    evidence_id: Mapped[str] = mapped_column(String(50), index=True)
    position: Mapped[int] = mapped_column(Integer)
    url: Mapped[str] = mapped_column(String(500))
    hash: Mapped[str] = mapped_column(String(64), index=True)
    perceptual_hash: Mapped[str | None] = mapped_column(String(16), nullable=True)
    lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    lon: Mapped[float | None] = mapped_column(Float, nullable=True)
    captured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
