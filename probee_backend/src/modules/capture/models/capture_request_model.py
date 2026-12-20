from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base_model import BaseModel


class CaptureRequest(BaseModel):
    """Enlace de un solo uso para que una persona registre una evidencia desde su teléfono.

    Lo pide un agente (MCP o asistente) con los datos de la evidencia. La foto o el video y la ubicación
    los entrega el navegador del teléfono, así el GPS no pasa por el agente ni lo escribe nadie.
    Solo se guarda el hash del token.
    """

    __tablename__ = "capture_requests"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    tenant_id: Mapped[str] = mapped_column(ForeignKey("tenants.id", ondelete="CASCADE"))
    user_id: Mapped[str] = mapped_column(ForeignKey("tenant_users.id", ondelete="CASCADE"))
    token_hash: Mapped[str] = mapped_column(String(64), unique=True)
    channel: Mapped[str] = mapped_column(String(20))
    project_id: Mapped[str] = mapped_column(String(50))
    work_item_id: Mapped[str] = mapped_column(String(50))
    result: Mapped[str] = mapped_column(String(20))
    criteria_met: Mapped[list] = mapped_column(JSONB, default=list)
    comment: Mapped[str] = mapped_column(String(200), default="")
    progress_pct: Mapped[float | None] = mapped_column(Float, nullable=True)
    # Videos o audios que el agente ya subió (upload_media): se adjuntan a la evidencia al usar el enlace.
    media_file_ids: Mapped[list] = mapped_column(JSONB, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    evidence_id: Mapped[str | None] = mapped_column(String(50), nullable=True)
