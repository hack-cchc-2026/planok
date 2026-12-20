from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.base_model import BaseModel
from src.modules.tenant.models.tenant_model import Tenant
from src.modules.tenant_user.models.project_permission_model import ProjectPermission
from src.modules.tenant_user.models.tenant_user_permission_model import (
    TenantUserPermission,
)


class TenantUser(BaseModel):
    __tablename__ = "tenant_users"
    __table_args__ = (UniqueConstraint("tenant_id", "email", name="uq_tenant_users_tenant_email"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    tenant_id: Mapped[str] = mapped_column(
        ForeignKey("tenants.id", ondelete="CASCADE"),
        index=True,
    )
    email: Mapped[str] = mapped_column(String(254))
    name: Mapped[str] = mapped_column(String(80))
    # Empresa de la persona (mandante, constructora, subcontrato, inspección): en un proyecto trabajan varias.
    company: Mapped[str | None] = mapped_column(String(120), default=None)
    password_hash: Mapped[str] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    tenant: Mapped[Tenant] = relationship(lazy="joined")
    permissions: Mapped[list[TenantUserPermission]] = relationship(
        lazy="selectin",
        cascade="all, delete-orphan",
        order_by=TenantUserPermission.id,
    )
    project_permissions: Mapped[list[ProjectPermission]] = relationship(
        lazy="selectin",
        cascade="all, delete-orphan",
        order_by=ProjectPermission.id,
    )

    def granted_permissions(self) -> list[tuple[str, str]]:
        """Permisos de la organización: valen en todos sus proyectos."""
        return [(permission.module, permission.action) for permission in self.permissions]

    def granted_project_permissions(self) -> dict[str, list[tuple[str, str]]]:
        """Permisos que se suman en cada proyecto, por id de proyecto."""
        by_project: dict[str, list[tuple[str, str]]] = {}
        for permission in self.project_permissions:
            by_project.setdefault(permission.project_id, []).append((permission.module, permission.action))
        return by_project
