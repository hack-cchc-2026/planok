from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.seed.services.load_seed_service import LoadSeedService
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.modules.tenant.services.get_tenant_service import TENANT_NOT_FOUND_MESSAGE


class LoadTenantDemoDataService:
    """Reemplaza el proyecto de la organización por los datos de ejemplo del auditorio."""

    def __init__(
        self,
        find_tenant_repository: FindTenantRepository,
        load_seed_service: LoadSeedService,
    ):
        self.find_tenant_repository = find_tenant_repository
        self.load_seed_service = load_seed_service

    async def execute(self, tenant_id: str) -> None:
        tenant = await self.find_tenant_repository.execute(tenant_id)
        if tenant is None:
            raise NotFoundException(TENANT_NOT_FOUND_MESSAGE)

        await self.load_seed_service.execute(tenant_id)
