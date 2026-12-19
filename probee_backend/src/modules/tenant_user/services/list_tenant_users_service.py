from src.modules.tenant_user.repositories.list_tenant_users_repository import (
    ListTenantUsersRepository,
)
from src.shared.helpers.tenant_user.build_tenant_user_schema_helper import (
    build_tenant_user_schema,
)
from src.shared.schemas.tenant_user_schemas import TenantUserSchema


class ListTenantUsersService:
    def __init__(self, list_tenant_users_repository: ListTenantUsersRepository):
        self.list_tenant_users_repository = list_tenant_users_repository

    async def execute(self, tenant_id: str) -> list[TenantUserSchema]:
        users = await self.list_tenant_users_repository.execute(tenant_id)
        return [build_tenant_user_schema(user) for user in users]
