from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.tenant.repositories.count_tenant_users_repository import (
    CountTenantUsersRepository,
)
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.modules.tenant.repositories.save_tenant_repository import SaveTenantRepository
from src.modules.tenant.services.get_tenant_service import TENANT_NOT_FOUND_MESSAGE
from src.shared.helpers.tenant.build_tenant_schema_helper import build_tenant_schema
from src.shared.schemas.tenant_schemas import TenantSchema, UpdateTenantRequestSchema


class UpdateTenantService:
    def __init__(
        self,
        find_tenant_repository: FindTenantRepository,
        save_tenant_repository: SaveTenantRepository,
        count_tenant_users_repository: CountTenantUsersRepository,
    ):
        self.find_tenant_repository = find_tenant_repository
        self.save_tenant_repository = save_tenant_repository
        self.count_tenant_users_repository = count_tenant_users_repository

    async def execute(self, tenant_id: str, request: UpdateTenantRequestSchema) -> TenantSchema:
        tenant = await self.find_tenant_repository.execute(tenant_id)
        if tenant is None:
            raise NotFoundException(TENANT_NOT_FOUND_MESSAGE)

        if request.name is not None:
            tenant.name = request.name
        if request.is_active is not None:
            tenant.is_active = request.is_active
        if request.enabled_modules is not None:
            tenant.enabled_modules = list(request.enabled_modules)
        if request.assistant_instructions is not None:
            tenant.assistant_instructions = request.assistant_instructions.strip()

        tenant = await self.save_tenant_repository.execute(tenant)
        user_count = await self.count_tenant_users_repository.execute(tenant_id)
        return build_tenant_schema(tenant, user_count)
