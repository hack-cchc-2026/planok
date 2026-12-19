from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Float, ForeignKeyConstraint, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base_model import BaseModel


class EvidenceMedia(BaseModel):
    """Video o audio que respalda una evidencia. El archivo vive en stored_files; aquí se guarda lo necesario para listarlo."""

    __tablename__ = "evidence_media"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "project_id", "evidence_id"],
            ["evidences.tenant_id", "evidences.project_id", "evidences.id"],
            name="fk_evidence_media_evidence",
            ondelete="CASCADE",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[str] = mapped_column(String(36), index=True)
    project_id: Mapped[str] = mapped_column(String(50))
    evidence_id: Mapped[str] = mapped_column(String(50), index=True)
    position: Mapped[int] = mapped_column(Integer)
    url: Mapped[str] = mapped_column(String(500))
    media_type: Mapped[str] = mapped_column(String(10))
    kind: Mapped[str] = mapped_column(String(10))
    filename: Mapped[str] = mapped_column(String(120))
    size_bytes: Mapped[int] = mapped_column(BigInteger)
    sha256: Mapped[str] = mapped_column(String(64), index=True)
    added_by: Mapped[str] = mapped_column(String(80))
    added_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # Dónde y cuándo se grabó el archivo: de la persona, o del archivo mismo si trae GPS.
    lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    lon: Mapped[float | None] = mapped_column(Float, nullable=True)
    captured_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
