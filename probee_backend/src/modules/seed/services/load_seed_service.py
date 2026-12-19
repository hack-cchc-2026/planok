from datetime import datetime

from src.modules.seed.repositories.replace_seed_data_repository import (
    ReplaceSeedDataRepository,
)
from src.shared.helpers.evidence.get_utc_now_helper import get_utc_now
from src.shared.helpers.seed.load_seed_data_helper import load_seed_data


class LoadSeedService:
    """Carga (o reemplaza) el proyecto del auditorio dentro de la organización."""

    def __init__(self, replace_seed_data_repository: ReplaceSeedDataRepository):
        self.replace_seed_data_repository = replace_seed_data_repository

    async def execute(self, tenant_id: str, now: datetime | None = None) -> None:
        seed = load_seed_data()
        await self.replace_seed_data_repository.execute(tenant_id, seed, now or get_utc_now())
