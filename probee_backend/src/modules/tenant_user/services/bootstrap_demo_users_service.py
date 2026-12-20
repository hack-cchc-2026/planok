import asyncio
from datetime import datetime
from uuid import uuid4

from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.modules.tenant_user.models.project_permission_model import ProjectPermission
from src.modules.tenant_user.models.tenant_user_model import TenantUser
from src.modules.tenant_user.models.tenant_user_permission_model import (
    TenantUserPermission,
)
from src.modules.tenant_user.repositories.find_tenant_user_by_email_repository import (
    FindTenantUserByEmailRepository,
)
from src.modules.tenant_user.repositories.save_tenant_user_repository import (
    SaveTenantUserRepository,
)
from src.shared.helpers.auth.hash_password_helper import hash_password

PROBEE_DEMO_COMPANY = "Probee demo"

# Usuarios de ejemplo que reproducen los roles del MVP (Auditor, Revisor, Mandante) más un administrador, y dos
# personas de otras empresas sin permisos de organización: solo trabajan en el proyecto de la semilla.
DEMO_USERS: list[dict] = [
    {
        "email": "admin@demo.probee.cl",
        "name": "Administración Demo",
        "company": PROBEE_DEMO_COMPANY,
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
        "company": PROBEE_DEMO_COMPANY,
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
        "company": PROBEE_DEMO_COMPANY,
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
        "company": "Inmobiliaria demo",
        "permissions": {
            "plan": ["read"],
            "dashboard": ["read"],
            "report": ["read"],
            "budget": ["read", "approve"],
            "assistant": ["read"],
            "mcp": ["read"],
        },
    },
    {
        "email": "constructora@demo.probee.cl",
        "name": "Carla Constructora",
        "company": "Constructora demo",
        "permissions": {},
        "seed_project_permissions": {
            "plan": ["read"],
            "evidence": ["read", "write"],
            "dashboard": ["read"],
            "budget": ["read", "write"],
        },
    },
    {
        "email": "inspector@demo.probee.cl",
        "name": "Iván Inspector",
        "company": "Inspección técnica demo",
        "permissions": {},
        "seed_project_permissions": {
            "plan": ["read"],
            "evidence": ["read"],
            "review": ["read", "approve"],
            "dashboard": ["read"],
            "report": ["read"],
        },
    },
]


class BootstrapDemoUsersService:
    """Crea los usuarios de ejemplo que falten y pone la empresa a los que no la tienen.

    Al arrancar no cambia la clave ni los permisos de los que ya existen. Con restore (reinicio de la demo), las dos
    personas de otras empresas vuelven a quedar como en la semilla: nombre, empresa, clave, sin permisos de
    organización y con sus permisos en el proyecto de la semilla.
    """

    def __init__(
        self,
        find_tenant_repository: FindTenantRepository,
        find_tenant_user_by_email_repository: FindTenantUserByEmailRepository,
        find_project_repository: FindProjectRepository,
        save_tenant_user_repository: SaveTenantUserRepository,
    ):
        self.find_tenant_repository = find_tenant_repository
        self.find_tenant_user_by_email_repository = find_tenant_user_by_email_repository
        self.find_project_repository = find_project_repository
        self.save_tenant_user_repository = save_tenant_user_repository

    async def execute(
        self, tenant_id: str, password: str, now: datetime, seed_project_id: str, restore: bool = False
    ) -> bool:
        if not password:
            return False

        tenant = await self.find_tenant_repository.execute(tenant_id)
        if tenant is None:
            return False

        seed_project = await self.find_project_repository.execute(tenant_id, seed_project_id)
        password_hash: str | None = None
        changed = False
        for demo_user in DEMO_USERS:
            user = await self.find_tenant_user_by_email_repository.execute(tenant_id, demo_user["email"])
            if user is not None and restore and "seed_project_permissions" in demo_user:
                password_hash = password_hash or await asyncio.to_thread(hash_password, password)
                project_id = seed_project_id if seed_project else None
                # Primero se borran los permisos anteriores y después se agregan, para no chocar con la llave única.
                self._restore_profile(user, demo_user, password_hash, project_id)
                await self.save_tenant_user_repository.execute(user)
                self._restore_project_permissions(user, demo_user, project_id, now)
                await self.save_tenant_user_repository.execute(user)
                changed = True
                continue
            if user is not None:
                if user.company is None:
                    user.company = demo_user["company"]
                    await self.save_tenant_user_repository.execute(user)
                    changed = True
                continue

            password_hash = password_hash or await asyncio.to_thread(hash_password, password)
            project_permissions = demo_user.get("seed_project_permissions", {}) if seed_project else {}
            await self.save_tenant_user_repository.execute(
                TenantUser(
                    id=str(uuid4()),
                    tenant_id=tenant_id,
                    email=demo_user["email"],
                    name=demo_user["name"],
                    company=demo_user["company"],
                    password_hash=password_hash,
                    is_active=True,
                    created_at=now,
                    permissions=[
                        TenantUserPermission(module=module, action=action)
                        for module, actions in demo_user["permissions"].items()
                        for action in actions
                    ],
                    project_permissions=[
                        ProjectPermission(
                            tenant_id=tenant_id,
                            project_id=seed_project_id,
                            module=module,
                            action=action,
                            granted_by=None,
                            granted_at=now,
                        )
                        for module, actions in project_permissions.items()
                        for action in actions
                    ],
                )
            )
            changed = True
        return changed

    @staticmethod
    def _restore_profile(user: TenantUser, demo_user: dict, password_hash: str, seed_project_id: str | None) -> None:
        user.name = demo_user["name"]
        user.company = demo_user["company"]
        user.password_hash = password_hash
        user.is_active = True
        user.permissions[:] = [
            TenantUserPermission(module=module, action=action)
            for module, actions in demo_user["permissions"].items()
            for action in actions
        ]
        if seed_project_id is not None:
            user.project_permissions[:] = [
                grant for grant in user.project_permissions if grant.project_id != seed_project_id
            ]

    @staticmethod
    def _restore_project_permissions(user: TenantUser, demo_user: dict, seed_project_id: str | None, now: datetime) -> None:
        if seed_project_id is None:
            return
        user.project_permissions.extend(
            ProjectPermission(
                tenant_id=user.tenant_id,
                project_id=seed_project_id,
                module=module,
                action=action,
                granted_by=None,
                granted_at=now,
            )
            for module, actions in demo_user["seed_project_permissions"].items()
            for action in actions
        )
