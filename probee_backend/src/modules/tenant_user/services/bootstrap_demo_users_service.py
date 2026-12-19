import asyncio
from datetime import datetime
from uuid import uuid4

from src.modules.tenant.repositories.count_tenant_users_repository import (
    CountTenantUsersRepository,
)
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.modules.tenant_user.models.tenant_user_model import TenantUser
from src.modules.tenant_user.models.tenant_user_permission_model import (
    TenantUserPermission,
)
from src.modules.tenant_user.repositories.save_tenant_user_repository import (
    SaveTenantUserRepository,
)
from src.shared.helpers.auth.hash_password_helper import hash_password

# Usuarios de ejemplo que reproducen los roles del MVP (Auditor, Revisor, Mandante) más un administrador.
DEMO_USERS: list[dict] = [
    {
        "email": "admin@demo.probee.cl",
        "name": "Administración Demo",
        "permissions": {
            "plan": ["read", "write", "approve"],
            "evidence": ["read", "write"],
            "review": ["read", "approve"],
            "dashboard": ["read"],
            "report": ["read"],
            "budget": ["read", "write", "approve"],
            "users": ["read", "write"],
            "assistant": ["read", "write"],
            "mcp": ["read", "write"],
        },
    },
    {
        "email": "auditor@demo.probee.cl",
        "name": "Daniela Auditora",
        "permissions": {
            "plan": ["read"],
            "evidence": ["read", "write"],
            "dashboard": ["read"],
            "assistant": ["read", "write"],
            "mcp": ["read", "write"],
        },
    },
    {
        "email": "revisor@demo.probee.cl",
        "name": "Roberto Revisor",
        "permissions": {
            "plan": ["read"],
            "evidence": ["read"],
            "review": ["read", "approve"],
            "dashboard": ["read"],
            "report": ["read"],
            "assistant": ["read", "write"],
            "mcp": ["read", "write"],
        },
    },
    {
        "email": "mandante@demo.probee.cl",
        "name": "Marta Mandante",
        "permissions": {
            "plan": ["read"],
            "dashboard": ["read"],
            "report": ["read"],
            "budget": ["read", "approve"],
            "assistant": ["read"],
            "mcp": ["read"],
        },
    },
]


class BootstrapDemoUsersService:
    def __init__(
        self,
        find_tenant_repository: FindTenantRepository,
        count_tenant_users_repository: CountTenantUsersRepository,
        save_tenant_user_repository: SaveTenantUserRepository,
    ):
        self.find_tenant_repository = find_tenant_repository
        self.count_tenant_users_repository = count_tenant_users_repository
        self.save_tenant_user_repository = save_tenant_user_repository

    async def execute(self, tenant_id: str, password: str, now: datetime) -> bool:
        if not password:
            return False

        tenant = await self.find_tenant_repository.execute(tenant_id)
        if tenant is None:
            return False

        user_count = await self.count_tenant_users_repository.execute(tenant_id)
        if user_count > 0:
            return False

        password_hash = await asyncio.to_thread(hash_password, password)
        for demo_user in DEMO_USERS:
            await self.save_tenant_user_repository.execute(
                TenantUser(
                    id=str(uuid4()),
                    tenant_id=tenant_id,
                    email=demo_user["email"],
                    name=demo_user["name"],
                    password_hash=password_hash,
                    is_active=True,
                    created_at=now,
                    permissions=[
                        TenantUserPermission(module=module, action=action)
                        for module, actions in demo_user["permissions"].items()
                        for action in actions
                    ],
                )
            )
        return True
