from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.tenant_user.models.tenant_user_model import TenantUser
from src.modules.tenant_user.models.tenant_user_permission_model import (
    TenantUserPermission,
)


class ReplaceTenantUserPermissionsRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, user: TenantUser, permissions: dict[str, list[str]]) -> TenantUser:
        user.permissions.clear()
        await self.session.flush()
        user.permissions.extend(
            TenantUserPermission(module=module, action=action)
            for module, actions in permissions.items()
            for action in actions
        )
        await self.session.commit()
        await self.session.refresh(user, attribute_names=["permissions", "tenant"])
        return user
