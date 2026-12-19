import pytest

from src.modules.agent_tools.services.tool_registry import (
    TOOLS,
    ToolError,
    available_tools,
    parse_tool_input,
)
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


def principal(permissions: dict[str, list[str]]) -> TenantPrincipalSchema:
    return TenantPrincipalSchema(
        user_id="u1",
        tenant_id="t1",
        tenant_slug="demo",
        tenant_name="Demo",
        name="Dani",
        email="d@demo.cl",
        enabled_modules=list(permissions),
        permissions=permissions,
    )


def names(tools) -> set[str]:
    return {tool.name for tool in tools}


class TestAvailableTools:
    @pytest.mark.unit
    def test_read_only_client_gets_no_write_tools(self):
        tools = available_tools(principal({"dashboard": ["read"], "report": ["read"]}), allow_write=False)

        assert names(tools) == {
            "get_my_access",
            "list_projects",
            "get_project_overview",
            "get_dashboard",
            "get_report",
            "list_activity",
        }

    @pytest.mark.unit
    def test_write_tools_require_both_channel_write_and_module_permission(self):
        auditor = principal({"plan": ["read"], "evidence": ["read", "write"]})

        assert "create_evidence" not in names(available_tools(auditor, allow_write=False))
        assert "create_evidence" in names(available_tools(auditor, allow_write=True))
        assert "review_evidence" not in names(available_tools(auditor, allow_write=True))

    @pytest.mark.unit
    def test_every_tool_has_an_object_schema(self):
        for tool in TOOLS:
            assert tool.input_schema()["type"] == "object", tool.name


class TestParseToolInput:
    @pytest.mark.unit
    def test_invalid_input_raises_tool_error_in_spanish(self):
        tool = next(tool for tool in TOOLS if tool.name == "review_evidence")

        with pytest.raises(ToolError, match="Revisa"):
            parse_tool_input(tool, {"evidenceId": "E1", "decision": "borrar"})
