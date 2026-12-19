from src.modules.seed.repositories.count_projects_repository import (
    CountProjectsRepository,
)
from src.modules.seed.services.load_seed_service import LoadSeedService


class LoadSeedIfEmptyService:
    def __init__(
        self,
        count_projects_repository: CountProjectsRepository,
        load_seed_service: LoadSeedService,
    ):
        self.count_projects_repository = count_projects_repository
        self.load_seed_service = load_seed_service

    async def execute(self, tenant_id: str) -> bool:
        project_count = await self.count_projects_repository.execute(tenant_id)
        if project_count > 0:
            return False

        await self.load_seed_service.execute(tenant_id)
        return True
