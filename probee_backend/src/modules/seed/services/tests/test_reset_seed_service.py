from unittest.mock import AsyncMock

import pytest

from src.core.config import settings
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.seed.services.reset_seed_service import ResetSeedService


class TestResetSeedService:
    @pytest.mark.unit
    async def test_disabled_reset_raises_not_found_without_loading(self, monkeypatch):
        monkeypatch.setattr(settings, "enable_demo_reset", False)
        load_seed_service = AsyncMock()
        reset_seed_service = ResetSeedService(load_seed_service)

        with pytest.raises(NotFoundException):
            await reset_seed_service.execute("tenant-1")

        load_seed_service.execute.assert_not_awaited()

    @pytest.mark.unit
    async def test_enabled_reset_loads_the_seed(self, monkeypatch):
        monkeypatch.setattr(settings, "enable_demo_reset", True)
        load_seed_service = AsyncMock()
        reset_seed_service = ResetSeedService(load_seed_service)

        await reset_seed_service.execute("tenant-1")

        load_seed_service.execute.assert_awaited_once_with("tenant-1")
