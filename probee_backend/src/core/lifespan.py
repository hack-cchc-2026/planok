import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.core.config import settings
from src.core.database import async_session_factory, engine
from src.modules.seed.repositories.count_projects_repository import (
    CountProjectsRepository,
)
from src.modules.seed.repositories.replace_seed_data_repository import (
    ReplaceSeedDataRepository,
)
from src.modules.seed.services.load_seed_if_empty_service import LoadSeedIfEmptyService
from src.modules.seed.services.load_seed_service import LoadSeedService
from src.shared.helpers.storage.build_storage_client_helper import build_storage_client

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logging.basicConfig(level=settings.log_level.upper())
    logger.info("Starting %s v%s", settings.app_name, settings.app_version)

    app.state.storage_client = build_storage_client()

    try:
        async with async_session_factory() as session:
            load_seed_if_empty_service = LoadSeedIfEmptyService(
                CountProjectsRepository(session),
                LoadSeedService(ReplaceSeedDataRepository(session)),
            )

            was_loaded = await load_seed_if_empty_service.execute()

        logger.info("Seed data loaded: %s", was_loaded)
    except Exception as error:
        logger.error("Seed load failed: error_type=%s", type(error).__name__)

    yield

    logger.info("Shutting down %s", settings.app_name)
    app.state.storage_client.close()
    await engine.dispose()
