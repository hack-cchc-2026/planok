"""Herramientas del asistente y MCP para estados de pago, contra la base: preparar, editar, enviar y revisar."""

from datetime import datetime, timezone
from unittest.mock import MagicMock

import pytest

from src.modules.agent_tools.services.tool_registry import TOOLS_BY_NAME, ToolContext, available_tools, parse_tool_input
from src.shared.constants.payment_constants import STATEMENT_NOT_REVIEWABLE_MESSAGE
from src.core.exceptions.conflict_exception import ConflictException
from test.e2e.payment.test_payment_statements_e2e import OWNER, PREPARER, imported_project, verify

NOW = datetime(2027, 12, 15, 18, tzinfo=timezone.utc)


async def run(factory, principal, name: str, raw: dict) -> dict:
    tool = TOOLS_BY_NAME[name]
    async with factory() as session:
        context = ToolContext(session=session, principal=principal, storage=MagicMock(), now=NOW)
        return await tool.handler(context, parse_tool_input(tool, raw))


class TestPaymentStatementTools:
    @pytest.mark.e2e
    async def test_the_preparer_and_the_owner_run_the_whole_cycle_with_tools(self, two_projects):
        project_id, items = await imported_project(two_projects)
        await verify(two_projects, project_id, "E1", items["2.1"], day=10)

        prepared = await run(two_projects, PREPARER, "prepare_payment_statement", {"projectId": project_id})
        edited = await run(
            two_projects,
            PREPARER,
            "update_declared_progress",
            {"projectId": project_id, "number": 1, "workItemId": items["2.3"], "declaredPct": 40},
        )
        await run(two_projects, PREPARER, "submit_payment_statement", {"projectId": project_id, "number": 1})
        observed = await run(
            two_projects, OWNER, "observe_payment_statement", {"projectId": project_id, "number": 1, "comment": "Falta 2.2"}
        )
        await verify(two_projects, project_id, "E2", items["2.2"], day=12)
        recalculated = await run(two_projects, PREPARER, "recalculate_payment_statement", {"projectId": project_id, "number": 1})
        await run(two_projects, PREPARER, "submit_payment_statement", {"projectId": project_id, "number": 1})
        approved = await run(two_projects, OWNER, "approve_payment_statement", {"projectId": project_id, "number": 1})

        assert (prepared["number"], prepared["status"], "lines" in prepared) == (1, "borrador", False)
        assert (edited["line"]["declaredPct"], edited["line"]["workItemId"]) == (40, items["2.3"])
        assert (observed["status"], observed["reviewComment"]) == ("observado", "Falta 2.2")
        assert recalculated["totals"]["periodDirectCost"] > prepared["totals"]["periodDirectCost"]
        assert (approved["status"], approved["reviewedBy"]) == ("aprobado", "Marta")
        with pytest.raises(ConflictException, match=STATEMENT_NOT_REVIEWABLE_MESSAGE):
            await run(two_projects, OWNER, "approve_payment_statement", {"projectId": project_id, "number": 1})

    @pytest.mark.e2e
    async def test_each_tool_needs_its_budget_permission(self, two_projects):
        preparer_tools = {tool.name for tool in available_tools(PREPARER, allow_write=True)}
        owner_tools = {tool.name for tool in available_tools(OWNER, allow_write=True)}
        read_only = {tool.name for tool in available_tools(OWNER, allow_write=False)}
        prepare = {"prepare_payment_statement", "recalculate_payment_statement", "update_declared_progress", "submit_payment_statement"}
        review = {"approve_payment_statement", "observe_payment_statement"}

        assert prepare <= preparer_tools and not review & preparer_tools
        assert review <= owner_tools and not prepare & owner_tools
        assert not (prepare | review) & read_only
