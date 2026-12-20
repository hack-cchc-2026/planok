from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, ForeignKeyConstraint, Index, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base_model import BaseModel


class ProjectPermission(BaseModel):
    """Permiso de una persona en un proyecto, que se suma a los de la organización."""

    __tablename__ = "project_permissions"
    __table_args__ = (
        ForeignKeyConstraint(
            ["tenant_id", "project_id"],
            ["projects.tenant_id", "projects.id"],
            name="fk_project_permissions_project",
            ondelete="CASCADE",
        ),
        UniqueConstraint("tenant_id", "project_id", "tenant_user_id", "module", "action", name="uq_project_permission"),
        Index("ix_project_permissions_user", "tenant_user_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_id: Mapped[str] = mapped_column(String(36))
    project_id: Mapped[str] = mapped_column(String(50))
    tenant_user_id: Mapped[str] = mapped_column(ForeignKey("tenant_users.id", ondelete="CASCADE"))
    module: Mapped[str] = mapped_column(String(30))
    action: Mapped[str] = mapped_column(String(20))
    granted_by: Mapped[str | None] = mapped_column(String(80), nullable=True)
    granted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
