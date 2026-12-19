import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker

from src.modules.seed.repositories.replace_seed_data_repository import (
    ReplaceSeedDataRepository,
)
from src.shared.constants.tenant_constants import DEMO_TENANT_ID
from src.shared.helpers.seed.load_seed_data_helper import load_seed_data

DATABASE_URL_VARIABLE = "INTEGRATION_DATABASE_URL"
BACKEND_ROOT = Path(__file__).resolve().parents[2]


def read_integration_database_url() -> str:
    database_url = os.environ.get(DATABASE_URL_VARIABLE)
    if not database_url:
        pytest.skip(f"{DATABASE_URL_VARIABLE} is not set: no Postgres available for this test")
    if not (make_url(database_url).database or "").endswith("_test"):
        pytest.fail(f"{DATABASE_URL_VARIABLE} must point to a database whose name ends with _test")

    return database_url


def migrate_database(database_url: str) -> None:
    url = make_url(database_url)
    environment = {
        **os.environ,
        "DB_USER": str(url.username),
        "DB_PASSWORD": str(url.password),
        "DB_NAME": str(url.database),
        "DB_HOST": str(url.host),
        "DB_PORT": str(url.port),
    }
    subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=BACKEND_ROOT,
        env=environment,
        check=True,
        capture_output=True,
    )


async def seed_database(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    session_factory = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False, autoflush=False)
    async with session_factory() as session:
        await ReplaceSeedDataRepository(session).execute(DEMO_TENANT_ID, load_seed_data(), datetime.now(timezone.utc))

    return session_factory

