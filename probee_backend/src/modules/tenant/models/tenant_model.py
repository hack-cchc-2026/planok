from datetime import datetime

from sqlalchemy import Boolean, DateTime, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base_model import BaseModel


class Tenant(BaseModel):
    __tablename__ = "tenants"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    slug: Mapped[str] = mapped_column(String(40), unique=True)
    name: Mapped[str] = mapped_column(String(120))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    enabled_modules: Mapped[list] = mapped_column(JSONB)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    # Instrucciones extra del asistente para esta organización (se configuran en el backoffice).
    assistant_instructions: Mapped[str] = mapped_column(Text, default="")
    # Modelo del asistente para esta organización. "platform" usa el del servidor.
    llm_provider: Mapped[str] = mapped_column(String(20), default="platform")
    llm_model: Mapped[str] = mapped_column(String(120), default="")
    llm_region: Mapped[str] = mapped_column(String(30), default="")
    llm_base_url: Mapped[str] = mapped_column(String(300), default="")
    llm_api_key_encrypted: Mapped[str] = mapped_column(Text, default="")
    llm_api_key_hint: Mapped[str] = mapped_column(String(8), default="")
