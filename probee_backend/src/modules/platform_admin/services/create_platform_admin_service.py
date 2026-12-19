import asyncio
from datetime import datetime
from uuid import uuid4

from src.core.exceptions.conflict_exception import ConflictException
from src.modules.platform_admin.models.platform_admin_model import PlatformAdmin
from src.modules.platform_admin.repositories.find_platform_admin_by_email_repository import (
    FindPlatformAdminByEmailRepository,
)
from src.modules.platform_admin.repositories.save_platform_admin_repository import (
    SavePlatformAdminRepository,
)
from src.shared.helpers.auth.hash_password_helper import hash_password
from src.shared.schemas.platform_admin_schemas import (
    CreatePlatformAdminRequestSchema,
    PlatformAdminSchema,
)


class CreatePlatformAdminService:
    def __init__(
        self,
        find_platform_admin_by_email_repository: FindPlatformAdminByEmailRepository,
        save_platform_admin_repository: SavePlatformAdminRepository,
    ):
        self.find_platform_admin_by_email_repository = find_platform_admin_by_email_repository
        self.save_platform_admin_repository = save_platform_admin_repository

    async def execute(
        self,
        request: CreatePlatformAdminRequestSchema,
        now: datetime,
    ) -> PlatformAdminSchema:
        existing = await self.find_platform_admin_by_email_repository.execute(request.email)
        if existing is not None:
            raise ConflictException("Ya existe un administrador con ese correo", "email")

        password_hash = await asyncio.to_thread(hash_password, request.password)
        admin = await self.save_platform_admin_repository.execute(
            PlatformAdmin(
                id=str(uuid4()),
                email=request.email,
                name=request.name,
                password_hash=password_hash,
                is_active=True,
                created_at=now,
            )
        )
        return PlatformAdminSchema.model_validate(admin)
