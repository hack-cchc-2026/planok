from src.core.config import settings
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.seed.services.load_seed_service import LoadSeedService


class ResetSeedService:
    def __init__(self, load_seed_service: LoadSeedService):
        self.load_seed_service = load_seed_service

    async def execute(self, tenant_id: str) -> None:
        if not settings.enable_demo_reset:
            raise NotFoundException()

        await self.load_seed_service.execute(tenant_id)
