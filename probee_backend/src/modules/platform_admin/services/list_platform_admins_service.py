from src.modules.platform_admin.repositories.list_platform_admins_repository import (
    ListPlatformAdminsRepository,
)
from src.shared.schemas.platform_admin_schemas import PlatformAdminSchema


class ListPlatformAdminsService:
    def __init__(self, list_platform_admins_repository: ListPlatformAdminsRepository):
        self.list_platform_admins_repository = list_platform_admins_repository

    async def execute(self) -> list[PlatformAdminSchema]:
        admins = await self.list_platform_admins_repository.execute()
        return [PlatformAdminSchema.model_validate(admin) for admin in admins]
