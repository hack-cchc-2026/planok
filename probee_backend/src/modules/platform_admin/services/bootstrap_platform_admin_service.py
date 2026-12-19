import asyncio
from datetime import datetime
from uuid import uuid4

from src.modules.platform_admin.models.platform_admin_model import PlatformAdmin
from src.modules.platform_admin.repositories.count_platform_admins_repository import (
    CountPlatformAdminsRepository,
)
from src.modules.platform_admin.repositories.save_platform_admin_repository import (
    SavePlatformAdminRepository,
)
from src.shared.helpers.auth.hash_password_helper import hash_password


class BootstrapPlatformAdminService:
    """Crea el primer administrador de plataforma desde el entorno si todavía no hay ninguno."""

    def __init__(
        self,
        count_platform_admins_repository: CountPlatformAdminsRepository,
        save_platform_admin_repository: SavePlatformAdminRepository,
    ):
        self.count_platform_admins_repository = count_platform_admins_repository
        self.save_platform_admin_repository = save_platform_admin_repository

    async def execute(self, email: str, password: str, name: str, now: datetime) -> bool:
        if not email.strip() or not password:
            return False

        admin_count = await self.count_platform_admins_repository.execute()
        if admin_count > 0:
            return False

        password_hash = await asyncio.to_thread(hash_password, password)
        await self.save_platform_admin_repository.execute(
            PlatformAdmin(
                id=str(uuid4()),
                email=email.strip().lower(),
                name=name.strip() or "Administración",
                password_hash=password_hash,
                is_active=True,
                created_at=now,
            )
        )
        return True
