from src.modules.seed.repositories.replace_seed_data_repository import (
    ReplaceSeedDataRepository,
)
from src.shared.helpers.seed.load_seed_data_helper import load_seed_data


class LoadSeedService:
    def __init__(self, replace_seed_data_repository: ReplaceSeedDataRepository):
        self.replace_seed_data_repository = replace_seed_data_repository

    async def execute(self, tenant_id: str) -> None:
        seed = load_seed_data()
        await self.replace_seed_data_repository.execute(tenant_id, seed)
