from src.modules.tenant.repositories.list_tenants_repository import ListTenantsRepository
from src.shared.helpers.tenant.build_tenant_schema_helper import build_tenant_schema
from src.shared.schemas.tenant_schemas import TenantSchema


class ListTenantsService:
    def __init__(self, list_tenants_repository: ListTenantsRepository):
        self.list_tenants_repository = list_tenants_repository

    async def execute(self) -> list[TenantSchema]:
        rows = await self.list_tenants_repository.execute()
        return [build_tenant_schema(tenant, user_count) for tenant, user_count in rows]
