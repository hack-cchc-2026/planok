from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from src.core.base_model import BaseModel


class TenantUserPermission(BaseModel):
    __tablename__ = "tenant_user_permissions"
    __table_args__ = (
        UniqueConstraint("tenant_user_id", "module", "action", name="uq_tenant_user_permission"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tenant_user_id: Mapped[str] = mapped_column(
        ForeignKey("tenant_users.id", ondelete="CASCADE"),
        index=True,
    )
    module: Mapped[str] = mapped_column(String(30))
    action: Mapped[str] = mapped_column(String(20))
