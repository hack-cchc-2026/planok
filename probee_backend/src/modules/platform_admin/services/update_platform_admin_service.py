import asyncio

from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.platform_admin.repositories.find_platform_admin_repository import (
    FindPlatformAdminRepository,
)
from src.modules.platform_admin.repositories.save_platform_admin_repository import (
    SavePlatformAdminRepository,
)
from src.shared.helpers.auth.hash_password_helper import hash_password
from src.shared.schemas.platform_admin_schemas import (
    PlatformAdminSchema,
    UpdatePlatformAdminRequestSchema,
)


class UpdatePlatformAdminService:
    def __init__(
        self,
        find_platform_admin_repository: FindPlatformAdminRepository,
        save_platform_admin_repository: SavePlatformAdminRepository,
    ):
        self.find_platform_admin_repository = find_platform_admin_repository
        self.save_platform_admin_repository = save_platform_admin_repository

    async def execute(
        self,
        admin_id: str,
        request: UpdatePlatformAdminRequestSchema,
        acting_admin_id: str,
    ) -> PlatformAdminSchema:
        admin = await self.find_platform_admin_repository.execute(admin_id)
        if admin is None:
            raise NotFoundException("No se encontró el administrador")

        if request.is_active is False and admin.id == acting_admin_id:
            raise ForbiddenException("No puedes desactivar tu propia cuenta")

        if request.name is not None:
            admin.name = request.name
        if request.is_active is not None:
            admin.is_active = request.is_active
        if request.password is not None:
            admin.password_hash = await asyncio.to_thread(hash_password, request.password)

        admin = await self.save_platform_admin_repository.execute(admin)
        return PlatformAdminSchema.model_validate(admin)
