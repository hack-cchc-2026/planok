import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI

from src.core.clients.storage_client import get_storage_client
from src.core.config import settings
from src.core.database import async_session_factory, engine
from src.modules.platform_admin.repositories.count_platform_admins_repository import (
    CountPlatformAdminsRepository,
)
from src.modules.platform_admin.repositories.save_platform_admin_repository import (
    SavePlatformAdminRepository,
)
from src.modules.platform_admin.services.bootstrap_platform_admin_service import (
    BootstrapPlatformAdminService,
)
from src.modules.seed.repositories.count_projects_repository import (
    CountProjectsRepository,
)
from src.modules.seed.repositories.replace_seed_data_repository import (
    ReplaceSeedDataRepository,
)
from src.modules.seed.services.load_seed_if_empty_service import LoadSeedIfEmptyService
from src.modules.seed.services.load_seed_service import LoadSeedService
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.modules.tenant_user.repositories.find_tenant_user_by_email_repository import (
    FindTenantUserByEmailRepository,
)
from src.modules.tenant_user.repositories.save_tenant_user_repository import (
    SaveTenantUserRepository,
)
from src.modules.tenant_user.services.bootstrap_demo_users_service import (
    BootstrapDemoUsersService,
)
from src.shared.constants.tenant_constants import DEMO_TENANT_ID
from src.shared.helpers.seed.load_seed_data_helper import load_seed_data

logger = logging.getLogger(__name__)


async def bootstrap_data() -> None:
    now = datetime.now(timezone.utc)

    async with async_session_factory() as session:
        demo_tenant = await FindTenantRepository(session).execute(DEMO_TENANT_ID)
        if demo_tenant is not None:
            load_seed_if_empty_service = LoadSeedIfEmptyService(
                CountProjectsRepository(session),
                LoadSeedService(ReplaceSeedDataRepository(session)),
            )
            was_loaded = await load_seed_if_empty_service.execute(DEMO_TENANT_ID)
            logger.info("Demo seed data loaded: %s", was_loaded)

            bootstrap_demo_users_service = BootstrapDemoUsersService(
                FindTenantRepository(session),
                FindTenantUserByEmailRepository(session),
                FindProjectRepository(session),
                SaveTenantUserRepository(session),
            )
            were_created = await bootstrap_demo_users_service.execute(
                DEMO_TENANT_ID, settings.demo_user_password, now, load_seed_data().project.id
            )
            logger.info("Demo users created or updated: %s", were_created)

    async with async_session_factory() as session:
        bootstrap_platform_admin_service = BootstrapPlatformAdminService(
            CountPlatformAdminsRepository(session),
            SavePlatformAdminRepository(session),
        )
        was_created = await bootstrap_platform_admin_service.execute(
            settings.platform_admin_email,
            settings.platform_admin_password,
            settings.platform_admin_name,
            now,
        )
        logger.info("Platform admin bootstrapped: %s", was_created)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logging.basicConfig(level=settings.log_level.upper())
    # httpx registra cada URL pedida; las de archivos de ChatGPT van firmadas y no deben quedar en el log.
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logger.info("Starting %s v%s", settings.app_name, settings.app_version)

    # Almacenamiento común (disco o S3) para fotos de evidencia, documentos y adjuntos.
    app.state.storage_client = get_storage_client()

    try:
        await bootstrap_data()
    except Exception as error:
        logger.error("Bootstrap failed: error_type=%s", type(error).__name__)

    yield

    logger.info("Shutting down %s", settings.app_name)
    await engine.dispose()
