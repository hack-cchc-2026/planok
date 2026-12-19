from datetime import date, datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest

from src.core.clients.llm_client import LlmUnavailableError
from src.modules.assistant.models.assistant_conversation_model import AssistantConversation
from src.modules.assistant.services import assistant_service as module
from src.modules.assistant.services.assistant_service import AssistantService, build_system_prompt
from src.shared.enums.project_status_enum import ProjectStatus
from src.shared.helpers.project.tests.project_support import build_project_model
from src.shared.schemas.assistant_schemas import AssistantProjectSchema
from src.modules.agent_tools.services.execute_tool_service import ToolResult
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

NOW = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)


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


class FakeLlm:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    async def converse(self, system, messages, tools, max_tokens):
        self.calls.append({"system": system, "messages": messages, "tools": [t["toolSpec"]["name"] for t in tools]})
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


def build_service(llm) -> AssistantService:
    service = AssistantService(AsyncMock(), llm, AsyncMock())
    conversation = AssistantConversation(id="c1", tenant_id="t1", user_id="u1", title="x", created_at=NOW, updated_at=NOW)
    conversation.messages = []

    async def add_message(conv, message):
        message.id = len(conv.messages) + 1
        conv.messages.append(message)
        return message

    service.conversations = SimpleNamespace(add_message=add_message, find=AsyncMock(return_value=conversation))
    return service


@pytest.fixture(autouse=True)
def patch_dependencies():
    with (
        patch.object(module, "record_activity", AsyncMock()),
        patch.object(module, "FindTenantRepository") as tenants,
        patch.object(module, "ListProjectsRepository") as projects,
    ):
        tenants.return_value.execute = AsyncMock(return_value=SimpleNamespace(assistant_instructions="Habla de usted.", llm_provider="platform", llm_model=""))
        projects.return_value.execute = AsyncMock(return_value=[build_project_model()])
        yield


class TestAssistantService:
    @pytest.mark.unit
    async def test_runs_the_tool_loop_and_returns_the_final_answer(self):
        llm = FakeLlm(
            [
                {"stopReason": "tool_use", "message": {"role": "assistant", "content": [{"toolUse": {"toolUseId": "t1", "name": "get_dashboard", "input": {}}}]}},
                {"stopReason": "end_turn", "message": {"role": "assistant", "content": [{"text": "El avance real es 27%."}]}},
            ]
        )
        service = build_service(llm)
        execute = AsyncMock(return_value=ToolResult({"actualProgress": 27}))

        with patch.object(module, "execute_tool", execute):
            view = await service.send_message(principal({"assistant": ["read"], "dashboard": ["read"]}), "c1", "¿Cómo vamos?", [], NOW)

        assert execute.await_args.args[0] == "get_dashboard"
        assert execute.await_args.kwargs["allow_write"] is False
        assert "get_dashboard" in llm.calls[0]["tools"]
        assert "create_evidence" not in llm.calls[0]["tools"]
        assert llm.calls[1]["messages"][-1]["content"][0]["toolResult"]["content"] == [{"json": {"actualProgress": 27}}]
        assert [message.text for message in view.messages] == ["¿Cómo vamos?", "", "El avance real es 27%."]
        assert view.messages[1].tool_calls[0].status == "success"

    @pytest.mark.unit
    async def test_write_tools_need_assistant_write(self):
        llm = FakeLlm([{"stopReason": "end_turn", "message": {"role": "assistant", "content": [{"text": "ok"}]}}])
        service = build_service(llm)

        await service.send_message(principal({"assistant": ["read", "write"], "evidence": ["read", "write"]}), "c1", "hola", [], NOW)

        assert "create_evidence" in llm.calls[0]["tools"]

    @pytest.mark.unit
    async def test_model_failure_is_shown_as_a_message(self):
        service = build_service(FakeLlm([LlmUnavailableError("No disponible")]))

        view = await service.send_message(principal({"assistant": ["read"]}), "c1", "hola", [], NOW)

        assert view.messages[-1].text == "No disponible"


class TestSystemPrompt:
    @pytest.mark.unit
    def test_includes_permissions_projects_and_tenant_instructions(self):
        projects = [
            AssistantProjectSchema(
                id="auditorium",
                name="Auditorio",
                status=ProjectStatus.ACTIVE,
                cutoff_date=date(2026, 12, 18),
                today=date(2026, 12, 18),
                is_default=True,
            ),
            AssistantProjectSchema(id="p2", name="Bodega", status=ProjectStatus.DRAFT, today=date(2026, 12, 19)),
        ]

        prompt = build_system_prompt(principal({"plan": ["read"]}), projects, "Habla de usted.")

        assert "plan: read" in prompt
        assert "«Auditorio» (projectId auditorium): activo, fecha de corte 2026-12-18" in prompt
        assert "se usa si no indicas projectId" in prompt
        assert "«Bodega» (projectId p2): borrador, sin fecha de corte, fecha de trabajo 2026-12-19" in prompt
        assert "Habla de usted." in prompt
        assert "confirmación explícita" in prompt


class TestVisibleProjects:
    @pytest.mark.unit
    async def test_lists_the_projects_with_their_working_date(self):
        service = build_service(FakeLlm([]))

        projects = await service._visible_projects(principal({"plan": ["read"]}), NOW)

        assert [(project.id, project.today, project.is_default) for project in projects] == [
            ("auditorium", date(2026, 12, 18), True)
        ]

    @pytest.mark.unit
    async def test_without_a_project_permission_there_are_no_projects(self):
        service = build_service(FakeLlm([]))

        assert await service._visible_projects(principal({"assistant": ["read"]}), NOW) == []
