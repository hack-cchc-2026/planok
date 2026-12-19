from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.tenant.repositories.count_tenant_users_repository import (
    CountTenantUsersRepository,
)
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.shared.helpers.tenant.build_tenant_schema_helper import build_tenant_schema
from src.shared.schemas.tenant_schemas import TenantSchema

TENANT_NOT_FOUND_MESSAGE = "No se encontró la organización"


class GetTenantService:
    def __init__(
        self,
        find_tenant_repository: FindTenantRepository,
        count_tenant_users_repository: CountTenantUsersRepository,
    ):
        self.find_tenant_repository = find_tenant_repository
        self.count_tenant_users_repository = count_tenant_users_repository

    async def execute(self, tenant_id: str) -> TenantSchema:
        tenant = await self.find_tenant_repository.execute(tenant_id)
        if tenant is None:
            raise NotFoundException(TENANT_NOT_FOUND_MESSAGE)

        user_count = await self.count_tenant_users_repository.execute(tenant_id)
        return build_tenant_schema(tenant, user_count)
