from datetime import datetime

from sqlalchemy import BigInteger, DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base_model import BaseModel


class StoredFile(BaseModel):
    """Archivo subido por una persona: foto de evidencia, documento o plano, o adjunto del asistente."""

    __tablename__ = "stored_files"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"), index=True)
    # Proyecto del documento (opcional). La llave foránea a projects vive en la migración 005:
    # al borrar el proyecto solo project_id queda en NULL, cosa que SQLAlchemy no sabe declarar.
    project_id: Mapped[str | None] = mapped_column(String(50), nullable=True)
    category: Mapped[str] = mapped_column(String(20), index=True)
    kind: Mapped[str] = mapped_column(String(10))
    filename: Mapped[str] = mapped_column(String(120))
    content_type: Mapped[str] = mapped_column(String(100))
    size_bytes: Mapped[int] = mapped_column(BigInteger)
    sha256: Mapped[str] = mapped_column(String(64), index=True)
    storage_key: Mapped[str] = mapped_column(String(300))
    description: Mapped[str] = mapped_column(String(300), default="")
    summary: Mapped[dict] = mapped_column(JSONB, default=dict)
    uploaded_by_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    uploaded_by_name: Mapped[str] = mapped_column(String(80))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
