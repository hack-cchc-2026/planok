from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.modules.agent_tools.services.tests.test_tool_registry import principal
from src.modules.agent_tools.services.tool_registry import (
    TOOLS_BY_NAME,
    ListEvidencesInput,
    NoInput,
    ProjectInput,
    ToolContext,
    ToolError,
    get_dashboard,
    list_evidences,
    list_projects,
    parse_tool_input,
    update_evidence,
)
from src.shared.helpers.project.tests.project_support import build_project_model
from src.shared.helpers.seed.load_seed_data_helper import load_seed_data

REGISTRY = "src.modules.agent_tools.services.tool_registry"
NOW = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
AUDITORIUM = build_project_model()
WAREHOUSE = build_project_model(
    id="p2",
    name="Bodega",
    status="activo",
    cutoff_date=None,
    created_at=datetime(2026, 12, 15, tzinfo=timezone.utc),
)


def repository_returning(value) -> MagicMock:
    repository = MagicMock()
    repository.return_value.execute = AsyncMock(return_value=value)
    return repository


def build_context() -> ToolContext:
    return ToolContext(
        session=MagicMock(),
        principal=principal({"plan": ["read"], "dashboard": ["read"], "evidence": ["read"]}),
        storage=MagicMock(),
        now=NOW,
    )


class TestProjectTools:
    @pytest.mark.unit
    async def test_list_projects_marks_the_default_and_the_working_date(self):
        with patch(f"{REGISTRY}.ListProjectsRepository", repository_returning([AUDITORIUM, WAREHOUSE])):
            data = await list_projects(build_context(), NoInput())

        assert [(item["id"], item["today"], item["isDefault"]) for item in data["projects"]] == [
            ("auditorium", "2026-12-18", True),
            ("p2", "2026-12-19", False),
        ]

    @pytest.mark.unit
    async def test_without_project_id_the_first_active_project_is_used_and_said(self):
        seed = load_seed_data()
        find_project = repository_returning(AUDITORIUM)
        with (
            patch(f"{REGISTRY}.ListProjectsRepository", repository_returning([WAREHOUSE, AUDITORIUM])),
            patch(f"{REGISTRY}.FindProjectRepository", find_project),
            patch(f"{REGISTRY}.ListWorkItemsRepository", repository_returning(seed.work_items)),
            patch(f"{REGISTRY}.ListEvidencesRepository", repository_returning(seed.evidences)),
        ):
            data = await get_dashboard(build_context(), ProjectInput())

        assert data["project"] == {"id": "auditorium", "name": "Auditorio (obra simulada)"}
        assert "primer proyecto activo" in data["projectNote"]
        assert data["actualProgress"] == 27

    @pytest.mark.unit
    async def test_with_project_id_that_project_is_used_without_a_note(self):
        find_project = repository_returning(WAREHOUSE)
        list_evidences_repository = repository_returning([])
        with (
            patch(f"{REGISTRY}.FindProjectRepository", find_project),
            patch(f"{REGISTRY}.ListEvidencesRepository", list_evidences_repository),
        ):
            data = await list_evidences(build_context(), ListEvidencesInput(projectId="p2"))

        assert (data["project"]["id"], "projectNote" in data, data["evidences"]) == ("p2", False, [])
        assert list_evidences_repository.return_value.execute.await_args.args[:2] == ("t1", "p2")

    @pytest.mark.unit
    async def test_an_unknown_project_id_is_a_tool_error(self):
        with patch(f"{REGISTRY}.FindProjectRepository", repository_returning(None)):
            with pytest.raises(ToolError, match="No se encontró el proyecto: otro"):
                await get_dashboard(build_context(), ProjectInput(projectId="otro"))

    @pytest.mark.unit
    @pytest.mark.parametrize(
        "name",
        ["get_project_overview", "get_dashboard", "get_report", "list_evidences", "get_evidence", "create_evidence", "review_evidence"],
    )
    def test_project_tools_accept_an_optional_project_id(self, name):
        tool = TOOLS_BY_NAME[name]

        assert "projectId" in tool.input_schema()["properties"]
        assert "projectId" not in tool.input_schema().get("required", [])

    @pytest.mark.unit
    def test_parse_accepts_project_id(self):
        args = parse_tool_input(TOOLS_BY_NAME["get_dashboard"], {"projectId": "p2"})

        assert args.project_id == "p2"


class TestUpdateEvidenceTool:
    @pytest.mark.unit
    async def test_corrects_the_evidence_in_the_given_project(self):
        evidence = MagicMock(id="E5", work_item_id="P07", result="observado", criteria_met=[], comment="", status="pendiente")
        service = MagicMock()
        service.return_value.execute = AsyncMock(return_value=evidence)
        with (
            patch(f"{REGISTRY}.FindProjectRepository", repository_returning(WAREHOUSE)),
            patch(f"{REGISTRY}.UpdateEvidenceService", service),
        ):
            args = parse_tool_input(TOOLS_BY_NAME["update_evidence"], {"projectId": "p2", "evidenceId": "E5", "result": "observado"})
            data = await update_evidence(build_context(), args)

        assert service.return_value.execute.await_args.args[1:3] == ("p2", "E5")
        assert data["project"] == {"id": "p2", "name": "Bodega"}
        assert data["id"] == "E5"
