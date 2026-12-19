import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from src.core.config import settings
from src.core.database import engine

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    logging.basicConfig(level=settings.log_level.upper())
    logger.info("Starting %s v%s", settings.app_name, settings.app_version)

    yield

    logger.info("Shutting down %s", settings.app_name)
    await engine.dispose()
