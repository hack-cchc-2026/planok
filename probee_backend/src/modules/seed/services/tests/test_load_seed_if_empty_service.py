from unittest.mock import AsyncMock

import pytest

from src.modules.seed.services.load_seed_if_empty_service import LoadSeedIfEmptyService


class TestLoadSeedIfEmptyService:
    @pytest.mark.unit
    async def test_loads_the_seed_when_there_are_no_projects(self):
        count_projects_repository = AsyncMock()
        count_projects_repository.execute.return_value = 0
        load_seed_service = AsyncMock()
        service = LoadSeedIfEmptyService(count_projects_repository, load_seed_service)

        was_loaded = await service.execute("tenant-1")

        assert was_loaded is True
        load_seed_service.execute.assert_awaited_once_with("tenant-1")
        count_projects_repository.execute.assert_awaited_once_with("tenant-1")

    @pytest.mark.unit
    async def test_keeps_existing_data_when_a_project_exists(self):
        count_projects_repository = AsyncMock()
        count_projects_repository.execute.return_value = 1
        load_seed_service = AsyncMock()
        service = LoadSeedIfEmptyService(count_projects_repository, load_seed_service)

        was_loaded = await service.execute("tenant-1")

        assert was_loaded is False
        load_seed_service.execute.assert_not_awaited()
