import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from test.support.database_support import (
    migrate_database,
    read_integration_database_url,
    seed_database,
)


@pytest.fixture(scope="session")
def migrated_database_url() -> str:
    database_url = read_integration_database_url()
    migrate_database(database_url)

    return database_url


@pytest.fixture
async def seeded_session_factory(migrated_database_url: str) -> async_sessionmaker[AsyncSession]:
    engine = create_async_engine(migrated_database_url, poolclass=NullPool)
    session_factory = await seed_database(engine)
    yield session_factory
    await engine.dispose()
