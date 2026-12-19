from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from src.modules.agent_tools.services.tests.test_tool_registry import names, principal
from src.modules.agent_tools.services.tool_registry import (
    TOOLS_BY_NAME,
    ProjectInput,
    ToolContext,
    available_tools,
    get_payment_statement,
    get_project_overview,
    list_payment_statements,
    parse_tool_input,
)
from src.shared.helpers.project.tests.project_support import build_project_model

REGISTRY = "src.modules.agent_tools.services.tool_registry"
NOW = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)
PROJECT = build_project_model(uf_value=41000, vat_pct=19)
PAYMENT_TOOLS = {"list_payment_statements", "get_payment_statement"}


def context(permissions: dict[str, list[str]]) -> ToolContext:
    return ToolContext(session=MagicMock(), principal=principal(permissions), storage=MagicMock(), now=NOW)


def returning(value) -> MagicMock:
    mock = MagicMock()
    mock.return_value.execute = AsyncMock(return_value=value)
    return mock


class TestPaymentStatementTools:
    @pytest.mark.unit
    def test_only_budget_read_sees_the_payment_tools_and_they_only_read(self):
        with_budget = names(available_tools(principal({"plan": ["read"], "budget": ["read"]}), allow_write=True))
        without_budget = names(available_tools(principal({"plan": ["read"], "dashboard": ["read"]}), allow_write=True))

        assert PAYMENT_TOOLS <= with_budget
        assert not PAYMENT_TOOLS & without_budget
        assert all(not TOOLS_BY_NAME[name].is_write for name in PAYMENT_TOOLS)

    @pytest.mark.unit
    async def test_list_and_get_use_the_project_and_the_number(self):
        summary = MagicMock()
        list_service = returning([summary])
        get_service = returning(MagicMock())
        with (
            patch(f"{REGISTRY}.FindProjectRepository", returning(PROJECT)),
            patch(f"{REGISTRY}.ListPaymentStatementsService", list_service),
            patch(f"{REGISTRY}.GetPaymentStatementService", get_service),
            patch(f"{REGISTRY}._dump", side_effect=lambda model: {"number": 2}),
        ):
            listed = await list_payment_statements(context({"budget": ["read"]}), ProjectInput(projectId="auditorium"))
            args = parse_tool_input(TOOLS_BY_NAME["get_payment_statement"], {"projectId": "auditorium", "number": 2})
            detail = await get_payment_statement(context({"budget": ["read"]}), args)

        assert listed["paymentStatements"] == [{"number": 2}]
        assert get_service.return_value.execute.await_args.args == ("t1", "auditorium", 2)
        assert detail["number"] == 2


class TestProjectOverviewAmounts:
    @pytest.mark.unit
    @pytest.mark.parametrize(("permissions", "uf_value"), [({"plan": ["read"]}, None), ({"plan": ["read"], "budget": ["read"]}, 41000)])
    async def test_the_uf_value_is_only_shown_with_budget_read(self, permissions, uf_value):
        with (
            patch(f"{REGISTRY}.FindProjectRepository", returning(PROJECT)),
            patch(f"{REGISTRY}.ListZonesRepository", returning([])),
            patch(f"{REGISTRY}.ListWorkItemsRepository", returning([])),
            patch(f"{REGISTRY}.ListEvidencesRepository", returning([])),
        ):
            data = await get_project_overview(context(permissions), ProjectInput(projectId="auditorium"))

        assert data["project"]["contract"]["ufValue"] == uf_value
        assert data["project"]["contract"]["vatPct"] == 19
