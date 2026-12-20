from src.core.config import settings
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.seed.services.load_seed_service import LoadSeedService
from src.modules.tenant_user.services.bootstrap_demo_users_service import BootstrapDemoUsersService
from src.shared.constants.tenant_constants import DEMO_TENANT_ID
from src.shared.helpers.evidence.get_utc_now_helper import get_utc_now
from src.shared.helpers.seed.load_seed_data_helper import load_seed_data


class ResetSeedService:
    def __init__(self, load_seed_service: LoadSeedService, demo_users_service: BootstrapDemoUsersService | None = None):
        self.load_seed_service = load_seed_service
        self.demo_users_service = demo_users_service

    async def execute(self, tenant_id: str) -> None:
        if not settings.enable_demo_reset:
            raise NotFoundException()

        now = get_utc_now()
        await self.load_seed_service.execute(tenant_id)
        # En la organización demo, la constructora y la inspección vuelven a quedar como en la semilla.
        if tenant_id == DEMO_TENANT_ID and self.demo_users_service is not None:
            await self.demo_users_service.execute(
                tenant_id, settings.demo_user_password, now, load_seed_data().project.id, restore=True
            )
