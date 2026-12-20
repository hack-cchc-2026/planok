"""Permisos por proyecto: lo efectivo es organización ∪ proyecto, y un proyecto sin permisos no existe (404)."""

from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

import httpx
import pytest
from sqlalchemy import delete

from src.core.config import settings
from src.core.database import get_session
from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.exceptions.not_found_exception import NotFoundException
from src.core.guards.tests.role_headers_support import principal_for
from src.modules.agent_tools.services import execute_tool_service
from src.modules.agent_tools.services.execute_tool_service import execute_tool
from src.modules.agent_tools.services.tool_registry import ToolContext, available_tools
from src.modules.capture.services.capture_service import CaptureService
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.modules.tenant_user.models.tenant_user_model import TenantUser
from src.modules.tenant_user.repositories.find_tenant_user_by_email_repository import FindTenantUserByEmailRepository
from src.modules.tenant_user.repositories.save_tenant_user_repository import SaveTenantUserRepository
from src.modules.tenant_user.services.bootstrap_demo_users_service import DEMO_USERS, BootstrapDemoUsersService
from src.main import create_app
from src.shared.constants.oauth_constants import MCP_TOKEN_TYPE, SCOPE_READ, SCOPE_WRITE
from src.shared.constants.tenant_constants import DEMO_TENANT_ID
from src.shared.enums.activity_channel_enum import ActivityChannel
from src.shared.enums.result_enum import Result
from src.shared.helpers.auth.create_access_token_helper import create_access_token
from src.shared.helpers.oauth.oauth_helpers import mcp_resource_url
from src.shared.helpers.tenant_user.build_tenant_principal_helper import build_tenant_principal
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from test.e2e.project.test_projects_e2e import SECOND_PROJECT_ID, SEED_PROJECT_ID, VIEWER, call

NOW = datetime(2026, 12, 18, 15, tzinfo=timezone.utc)
CONSTRUCTORA = "constructora@demo.probee.cl"
INSPECTOR = "inspector@demo.probee.cl"
# Administra personas y ve todo; no hace falta que tenga el resto.
ADMIN = VIEWER.model_copy(
    update={
        "name": "Ana Admin",
        "permissions": {**VIEWER.permissions, "budget": ["read", "write", "approve"], "users": ["read", "write"]},
        "enabled_modules": [*VIEWER.enabled_modules, "budget", "users", "assistant", "mcp"],
    }
)


def only_in_project(project_permissions: dict[str, dict[str, list[str]]]) -> TenantPrincipalSchema:
    """Persona de otra empresa: sin permisos de organización, solo en algunos proyectos."""
    return principal_for("auditor", "Carlos").model_copy(
        update={
            "company": "Constructora demo",
            "permissions": {},
            "enabled_modules": ["plan", "evidence", "review", "dashboard", "report", "budget", "assistant", "mcp"],
            "project_permissions": project_permissions,
        }
    )


@pytest.fixture
async def demo_people(two_projects):
    """Crea los usuarios de ejemplo (con las dos personas de otras empresas) en la base de pruebas."""
    emails = [user["email"] for user in DEMO_USERS]
    async with two_projects() as session:
        await session.execute(delete(TenantUser).where(TenantUser.email.in_(emails)))
        await session.commit()
        await BootstrapDemoUsersService(
            FindTenantRepository(session),
            FindTenantUserByEmailRepository(session),
            FindProjectRepository(session),
            SaveTenantUserRepository(session),
        ).execute(DEMO_TENANT_ID, "clave-de-prueba-larga", NOW, SEED_PROJECT_ID)

    yield two_projects

    async with two_projects() as session:
        await session.execute(delete(TenantUser).where(TenantUser.email.in_(emails)))
        await session.commit()


async def principal_of(factory, email: str) -> TenantPrincipalSchema:
    async with factory() as session:
        user = await FindTenantUserByEmailRepository(session).execute(DEMO_TENANT_ID, email)
        return build_tenant_principal(user)


async def run_tool(factory, principal, name: str, raw: dict, channel: ActivityChannel) -> dict:
    async with factory() as session:
        context = ToolContext(session, principal, MagicMock(), NOW, channel=channel.value)
        result = await execute_tool(name, raw, context, channel, allow_write=True)
        return result.data


@pytest.fixture(autouse=True)
def no_activity_log(monkeypatch):
    # El registro de actividad usa la base de la aplicación; en estas pruebas no se revisa.
    async def skip(entry):
        return None

    monkeypatch.setattr(execute_tool_service, "record_activity", skip)


class TestWebIsolation:
    @pytest.mark.e2e
    async def test_a_person_only_in_one_project_sees_only_that_project(self, two_projects):
        carla = only_in_project({SEED_PROJECT_ID: {"plan": ["read"], "evidence": ["read", "write"], "dashboard": ["read"]}})

        listed = await call(two_projects, "GET", "/projects", carla)
        own = await call(two_projects, "GET", f"/projects/{SEED_PROJECT_ID}/evidences", carla)
        other = [
            await call(two_projects, "GET", f"/projects/{SECOND_PROJECT_ID}{suffix}", carla)
            for suffix in ("", "/evidences", "/dashboard", "/payment-statements", "/plan-sheets")
        ]

        assert [item["id"] for item in listed.json()] == [SEED_PROJECT_ID]
        assert own.status_code == 200
        assert [response.status_code for response in other] == [404] * 5
        assert other[1].json()["error"] == "No se encontró el proyecto"

    @pytest.mark.e2e
    async def test_budget_is_resolved_per_project(self, two_projects):
        carla = only_in_project(
            {SEED_PROJECT_ID: {"dashboard": ["read"], "budget": ["read"]}, SECOND_PROJECT_ID: {"dashboard": ["read"]}}
        )

        with_budget = await call(two_projects, "GET", f"/projects/{SEED_PROJECT_ID}/payment-statements", carla)
        without_budget = await call(two_projects, "GET", f"/projects/{SECOND_PROJECT_ID}/payment-statements", carla)

        assert (with_budget.status_code, without_budget.status_code) == (200, 403)

    @pytest.mark.e2e
    async def test_organization_permissions_count_in_every_project(self, two_projects):
        listed = await call(two_projects, "GET", "/projects", VIEWER)

        assert [item["id"] for item in listed.json()] == [SEED_PROJECT_ID, SECOND_PROJECT_ID]

    @pytest.mark.e2e
    async def test_no_permission_anywhere_cannot_list_projects(self, two_projects):
        response = await call(two_projects, "GET", "/projects", only_in_project({}))

        assert response.status_code == 403


class TestToolsIsolation:
    @pytest.mark.e2e
    @pytest.mark.parametrize("channel", [ActivityChannel.ASSISTANT, ActivityChannel.MCP])
    async def test_assistant_and_mcp_only_reach_visible_projects(self, two_projects, channel):
        carla = only_in_project({SEED_PROJECT_ID: {"plan": ["read"], "dashboard": ["read"], "budget": ["read"]}})

        listed = await run_tool(two_projects, carla, "list_projects", {}, channel)
        dashboard = await run_tool(two_projects, carla, "get_dashboard", {"projectId": SEED_PROJECT_ID}, channel)
        hidden = await run_tool(two_projects, carla, "get_dashboard", {"projectId": SECOND_PROJECT_ID}, channel)

        assert [item["id"] for item in listed["projects"]] == [SEED_PROJECT_ID]
        assert "error" not in dashboard
        assert hidden == {"error": f"No se encontró el proyecto: {SECOND_PROJECT_ID}"}

    @pytest.mark.e2e
    async def test_budget_tools_follow_the_project(self, two_projects):
        carla = only_in_project({SEED_PROJECT_ID: {"dashboard": ["read"]}, SECOND_PROJECT_ID: {"dashboard": ["read"], "budget": ["read"]}})

        here = await run_tool(
            two_projects, carla, "list_payment_statements", {"projectId": SEED_PROJECT_ID}, ActivityChannel.MCP
        )
        there = await run_tool(
            two_projects, carla, "list_payment_statements", {"projectId": SECOND_PROJECT_ID}, ActivityChannel.MCP
        )

        assert here == {"error": "No tienes permiso para esta acción en este proyecto"}
        assert "error" not in there
        # La herramienta se ofrece porque tiene presupuesto en algún proyecto.
        assert "list_payment_statements" in {tool.name for tool in available_tools(carla, allow_write=False)}

    @pytest.mark.e2e
    async def test_get_my_access_shows_organization_and_project_permissions(self, two_projects):
        carla = only_in_project({SEED_PROJECT_ID: {"evidence": ["read"]}})

        access = await run_tool(two_projects, carla, "get_my_access", {}, ActivityChannel.ASSISTANT)

        assert access["company"] == "Constructora demo"
        assert access["permissions"] == {}
        assert access["projectPermissions"] == {SEED_PROJECT_ID: {"evidence": ["read"]}}


async def call_mcp(factory, email: str, scope: str, tool: str | None, arguments: dict | None = None) -> httpx.Response:
    """Llama al servidor MCP de la organización demo con un token OAuth de la persona y el alcance indicado."""
    async with factory() as session:
        user = await FindTenantUserByEmailRepository(session).execute(DEMO_TENANT_ID, email)
    token = create_access_token(
        subject=user.id,
        audience=mcp_resource_url(settings.public_base, "demo"),
        secret=settings.jwt_secret,
        now=datetime.now(timezone.utc),
        expires_in=timedelta(minutes=5),
        extra_claims={"tid": DEMO_TENANT_ID, "scope": scope, "client_id": "pruebas", "typ": MCP_TOKEN_TYPE},
    )
    app = create_app()

    async def override_session():
        async with factory() as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    message = (
        {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": tool, "arguments": arguments or {}}}
        if tool
        else {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
    )
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        return await client.post("/mcp/demo", json=message, headers={"Authorization": f"Bearer {token}"})


class TestCreateProjectTool:
    """create_project no recibe projectId: vale solo plan:write de la organización, como el botón de la web."""

    @pytest.mark.e2e
    @pytest.mark.parametrize("channel", [ActivityChannel.ASSISTANT, ActivityChannel.MCP])
    async def test_plan_write_in_the_organization_creates_a_draft_listed_for_its_creator(self, two_projects, channel, monkeypatch):
        logged = []

        async def keep(entry):
            logged.append(entry)

        monkeypatch.setattr(execute_tool_service, "record_activity", keep)
        admin = ADMIN.model_copy(update={"permissions": {**ADMIN.permissions, "plan": ["read", "write"]}})

        created = await run_tool(two_projects, admin, "create_project", {"name": f"Prueba create_project {channel.value}"}, channel)
        listed = await run_tool(two_projects, admin, "list_projects", {}, channel)

        project = created["project"]
        assert project["status"] == "borrador"
        assert project["id"] in {item["id"] for item in listed["projects"]}
        assert admin.project_permissions == {}
        assert [(entry.action, entry.status.value, entry.channel) for entry in logged[:1]] == [("tool.create_project", "success", channel)]

    @pytest.mark.e2e
    async def test_plan_write_only_in_a_project_does_not_create_projects(self, demo_people):
        carla = await principal_of(demo_people, CONSTRUCTORA)
        carla = carla.model_copy(update={"project_permissions": {SEED_PROJECT_ID: {**carla.project_permissions[SEED_PROJECT_ID], "plan": ["read", "write"]}}})

        denied = await run_tool(demo_people, carla, "create_project", {"name": "Obra de Carla"}, ActivityChannel.MCP)

        assert denied == {"error": "No tienes permiso para esta acción"}
        assert "create_project" not in {tool.name for tool in available_tools(carla, allow_write=True)}

    @pytest.mark.e2e
    async def test_over_mcp_it_needs_the_write_scope(self, demo_people):
        admin = "admin@demo.probee.cl"

        read_only_list = await call_mcp(demo_people, admin, SCOPE_READ, None)
        read_only_call = await call_mcp(demo_people, admin, SCOPE_READ, "create_project", {"name": "Sin alcance"})
        with_write = await call_mcp(demo_people, admin, f"{SCOPE_READ} {SCOPE_WRITE}", "create_project", {"name": "Con alcance"})

        assert "create_project" not in {tool["name"] for tool in read_only_list.json()["result"]["tools"]}
        assert read_only_call.status_code == 403
        assert "insufficient_scope" in read_only_call.headers["www-authenticate"]
        assert with_write.json()["result"]["structuredContent"]["project"]["status"] == "borrador"


class TestProjectMembers:
    @pytest.mark.e2e
    async def test_admin_adds_changes_and_removes_a_person_from_a_project(self, demo_people):
        carla = await principal_of(demo_people, CONSTRUCTORA)

        before = await call(demo_people, "GET", "/projects", carla)
        added = await call(
            demo_people,
            "PUT",
            f"/users/{carla.user_id}/projects/{SECOND_PROJECT_ID}/permissions",
            ADMIN,
            json={"permissions": {"plan": ["read"], "budget": ["read"]}},
        )
        members = await call(demo_people, "GET", f"/projects/{SECOND_PROJECT_ID}/members", ADMIN)
        carla = await principal_of(demo_people, CONSTRUCTORA)
        after_add = await call(demo_people, "GET", "/projects", carla)
        removed = await call(demo_people, "DELETE", f"/projects/{SECOND_PROJECT_ID}/members/{carla.user_id}", ADMIN)
        carla = await principal_of(demo_people, CONSTRUCTORA)
        after_remove = await call(demo_people, "GET", f"/projects/{SECOND_PROJECT_ID}/dashboard", carla)

        assert [item["id"] for item in before.json()] == [SEED_PROJECT_ID]
        assert added.status_code == 200
        assert (added.json()["projectPermissions"], added.json()["grantedBy"]) == (
            {"plan": ["read"], "budget": ["read"]},
            "Ana Admin",
        )
        member = next(item for item in members.json() if item["email"] == CONSTRUCTORA)
        assert member["company"] == "Constructora demo"
        # Las personas con permisos de organización también trabajan en el proyecto.
        assert "admin@demo.probee.cl" in {item["email"] for item in members.json()}
        assert [item["id"] for item in after_add.json()] == [SEED_PROJECT_ID, SECOND_PROJECT_ID]
        assert removed.status_code == 204
        assert after_remove.status_code == 404

    @pytest.mark.e2e
    async def test_only_project_modules_can_be_given_in_a_project(self, demo_people):
        carla = await principal_of(demo_people, CONSTRUCTORA)

        response = await call(
            demo_people,
            "PUT",
            f"/users/{carla.user_id}/projects/{SECOND_PROJECT_ID}/permissions",
            ADMIN,
            json={"permissions": {"users": ["write"]}},
        )

        assert (response.status_code, response.json()["field"]) == (400, "permissions")

    @pytest.mark.e2e
    async def test_without_users_write_members_cannot_be_changed(self, demo_people):
        carla = await principal_of(demo_people, CONSTRUCTORA)
        body = {"permissions": {"plan": ["read"]}}

        listed = await call(demo_people, "GET", f"/projects/{SEED_PROJECT_ID}/members", VIEWER)
        changed = await call(
            demo_people, "PUT", f"/users/{carla.user_id}/projects/{SEED_PROJECT_ID}/permissions", VIEWER, json=body
        )
        removed = await call(demo_people, "DELETE", f"/projects/{SEED_PROJECT_ID}/members/{carla.user_id}", VIEWER)

        assert (listed.status_code, changed.status_code, removed.status_code) == (403, 403, 403)


class TestDemoPeople:
    @pytest.mark.e2e
    async def test_the_constructora_works_only_in_the_auditorium(self, demo_people):
        carla = await principal_of(demo_people, CONSTRUCTORA)

        listed = await call(demo_people, "GET", "/projects", carla)
        statements = await call(demo_people, "GET", f"/projects/{SEED_PROJECT_ID}/payment-statements", carla)
        review = await call(
            demo_people, "PATCH", f"/projects/{SEED_PROJECT_ID}/evidences/E5", carla, json={"status": "verificada"}
        )
        other = await call(demo_people, "GET", f"/projects/{SECOND_PROJECT_ID}/evidences", carla)

        assert (carla.company, carla.permissions) == ("Constructora demo", {})
        assert [item["id"] for item in listed.json()] == [SEED_PROJECT_ID]
        assert (statements.status_code, review.status_code, other.status_code) == (200, 403, 404)

    @pytest.mark.e2e
    async def test_the_inspector_reviews_without_seeing_amounts(self, demo_people):
        ines = await principal_of(demo_people, INSPECTOR)

        statements = await call(demo_people, "GET", f"/projects/{SEED_PROJECT_ID}/payment-statements", ines)
        review = await call(
            demo_people, "PATCH", f"/projects/{SEED_PROJECT_ID}/evidences/E5", ines, json={"status": "verificada"}
        )

        assert statements.status_code == 403
        assert review.status_code == 200
        assert (review.json()["reviewedBy"], review.json()["reviewedByCompany"]) == (
            "Iván Inspector",
            "Inspección técnica demo",
        )

    @pytest.mark.e2e
    async def test_existing_demo_users_get_their_company(self, demo_people):
        companies = {user["email"]: (await principal_of(demo_people, user["email"])).company for user in DEMO_USERS}

        assert companies["mandante@demo.probee.cl"] == "Inmobiliaria demo"
        assert {companies["admin@demo.probee.cl"], companies["auditor@demo.probee.cl"]} == {"Probee demo"}

    @pytest.mark.e2e
    async def test_the_inspector_also_sees_plan_and_report_in_the_auditorium(self, demo_people):
        ivan = await principal_of(demo_people, INSPECTOR)

        assert (ivan.company, ivan.permissions) == ("Inspección técnica demo", {})
        assert ivan.project_permissions[SEED_PROJECT_ID] == {
            "plan": ["read"],
            "evidence": ["read"],
            "review": ["read", "approve"],
            "dashboard": ["read"],
            "report": ["read"],
        }

    @pytest.mark.e2e
    async def test_the_demo_reset_restores_the_demo_people(self, demo_people, monkeypatch):
        monkeypatch.setattr(settings, "enable_demo_reset", True)
        monkeypatch.setattr(settings, "demo_user_password", "clave-de-prueba-larga")
        carla = await principal_of(demo_people, CONSTRUCTORA)
        async with demo_people() as session:
            user = await FindTenantUserByEmailRepository(session).execute(DEMO_TENANT_ID, CONSTRUCTORA)
            user.name = "Otro nombre"
            user.project_permissions[:] = []
            await session.commit()

        response = await call(demo_people, "POST", "/seed/reset", ADMIN.model_copy(
            update={"permissions": {**ADMIN.permissions, "plan": ["read", "write", "approve"]}}
        ))
        restored = await principal_of(demo_people, CONSTRUCTORA)

        assert response.status_code == 204
        assert (restored.user_id, restored.name, restored.company) == (carla.user_id, "Carla Constructora", "Constructora demo")
        assert restored.project_permissions == carla.project_permissions


class TestProjectIdQueryAndCapture:
    @pytest.mark.e2e
    async def test_documents_by_project_id_answer_404_or_403(self, two_projects):
        carla = only_in_project({SEED_PROJECT_ID: {"plan": ["read"]}, SECOND_PROJECT_ID: {"dashboard": ["read"]}})

        own = await call(two_projects, "GET", f"/documents?projectId={SEED_PROJECT_ID}", carla)
        without_plan = await call(two_projects, "GET", f"/documents?projectId={SECOND_PROJECT_ID}", carla)
        hidden = await call(two_projects, "GET", "/documents?projectId=otra-obra", carla)
        organization = await call(two_projects, "GET", "/documents", carla)

        assert (own.status_code, without_plan.status_code, hidden.status_code, organization.status_code) == (200, 403, 404, 403)

    @pytest.mark.e2e
    async def test_a_capture_link_answers_404_once_the_project_is_gone_for_the_person(self, demo_people):
        carla = await principal_of(demo_people, CONSTRUCTORA)
        async with demo_people() as session:
            with pytest.raises(NotFoundException, match="No se encontró el proyecto"):
                await CaptureService(session, MagicMock()).create(
                    carla, "mcp", SECOND_PROJECT_ID, "P01", Result.COMPLIES, [], "", NOW
                )
            _, token = await CaptureService(session, MagicMock()).create(
                carla, "mcp", SEED_PROJECT_ID, "P01", Result.COMPLIES, [], "", NOW
            )
        async with demo_people() as session:
            user = await FindTenantUserByEmailRepository(session).execute(DEMO_TENANT_ID, CONSTRUCTORA)
            user.project_permissions[:] = [grant for grant in user.project_permissions if grant.module == "dashboard"]
            await session.commit()
        async with demo_people() as session:
            with pytest.raises(ForbiddenException):
                await CaptureService(session, MagicMock()).describe(token, NOW)
        async with demo_people() as session:
            user = await FindTenantUserByEmailRepository(session).execute(DEMO_TENANT_ID, CONSTRUCTORA)
            user.project_permissions[:] = []
            await session.commit()
        async with demo_people() as session:
            with pytest.raises(NotFoundException, match="No se encontró el proyecto"):
                await CaptureService(session, MagicMock()).describe(token, NOW)
