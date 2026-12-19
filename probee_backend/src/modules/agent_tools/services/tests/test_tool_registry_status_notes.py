from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.modules.agent_tools.services.tool_registry import (
    ProjectInput,
    ToolContext,
    get_dashboard,
    get_project_overview,
)
from src.modules.agent_tools.services.tests.test_tool_registry import principal
from src.shared.helpers.project.tests.project_support import build_project_model
from src.shared.helpers.seed.load_seed_data_helper import load_seed_data

REGISTRY = "src.modules.agent_tools.services.tool_registry"


def build_project(seed) -> SimpleNamespace:
    return build_project_model(cutoff_date=seed.project.cutoff_date)


def repository_returning(value) -> MagicMock:
    repository = MagicMock()
    repository.return_value.execute = AsyncMock(return_value=value)
    return repository


def build_context() -> ToolContext:
    return ToolContext(
        session=MagicMock(),
        principal=principal({"plan": ["read"], "dashboard": ["read"]}),
        storage=MagicMock(),
        now=datetime(2026, 12, 18, tzinfo=timezone.utc),
    )


def patch_seed_repositories():
    seed = load_seed_data()
    return (
        patch(f"{REGISTRY}.FindProjectRepository", repository_returning(build_project(seed))),
        patch(f"{REGISTRY}.ListProjectsRepository", repository_returning([build_project(seed)])),
        patch(f"{REGISTRY}.ListZonesRepository", repository_returning(seed.zones)),
        patch(f"{REGISTRY}.ListWorkItemsRepository", repository_returning(seed.work_items)),
        patch(f"{REGISTRY}.ListEvidencesRepository", repository_returning(seed.evidences)),
    )


class TestToolRegistryStatusNotes:
    @pytest.mark.unit
    async def test_project_overview_gives_each_work_item_its_status_and_notes(self):
        find, projects, zones, work_items, evidences = patch_seed_repositories()
        with find, projects, zones, work_items, evidences:
            data = await get_project_overview(build_context(), ProjectInput())

        by_id = {item["id"]: item for item in data["workItems"]}
        assert (by_id["P03"]["status"], by_id["P03"]["statusNotes"]) == ("atrasada", ["en_revision"])
        assert (by_id["P07"]["status"], by_id["P07"]["statusNotes"]) == ("en_revision", [])

    @pytest.mark.unit
    async def test_dashboard_exposes_the_status_notes(self):
        find, projects, zones, work_items, evidences = patch_seed_repositories()
        with find, projects, zones, work_items, evidences:
            data = await get_dashboard(build_context(), ProjectInput())

        assert data["statusNotes"] == {"P03": ["en_revision"]}
        assert data["statuses"]["P03"] == "atrasada"
