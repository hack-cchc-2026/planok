"""Varios proyectos por organización: aislamiento entre proyectos y entre organizaciones, y rutas antiguas."""

from datetime import datetime, timezone

import httpx
import pytest
from fastapi import FastAPI
from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.core.database import get_session
from src.core.guards.get_current_tenant_user_guard import get_current_tenant_user
from src.core.guards.tests.role_headers_support import principal_for
from src.main import create_app
from src.modules.project.models.project_model import Project
from src.modules.seed.repositories.replace_seed_data_repository import ReplaceSeedDataRepository
from src.modules.tenant.models.tenant_model import Tenant
from src.shared.constants.tenant_constants import DEMO_TENANT_ID
from src.shared.helpers.seed.load_seed_data_helper import load_seed_data
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

API = "/api/v1"
SEED_PROJECT_ID = "auditorium"
SECOND_PROJECT_ID = "bodega"
OTHER_TENANT_ID = "00000000-0000-0000-0000-0000000000aa"
OTHER_TENANT_PROJECT_ID = "obra-ajena"
# Revisor con todo lo de lectura: ve proyecto, evidencias, panel e informe, y puede confirmar o rechazar.
VIEWER = principal_for("revisor", "Dani")


def plan_manager(*actions: str) -> TenantPrincipalSchema:
    return VIEWER.model_copy(update={"permissions": {**VIEWER.permissions, "plan": ["read", *actions]}})


def build_seed(project_id: str, name: str, evidence_ids: set[str]):
    """Datos de la semilla en otro proyecto, solo con algunas evidencias."""
    seed = load_seed_data()
    return seed.model_copy(
        update={
            "project": seed.project.model_copy(update={"id": project_id, "name": name}),
            "evidences": [evidence for evidence in seed.evidences if evidence.id in evidence_ids],
        }
    )


@pytest.fixture
async def two_projects(seeded_session_factory):
    """Proyecto del auditorio (semilla) y "bodega" en la misma organización, con su propio E1 sobre P01.

    También crea otra organización con un proyecto, para probar que su id responde 404.
    """
    async with seeded_session_factory() as session:
        await session.execute(delete(Project).where(Project.tenant_id == DEMO_TENANT_ID, Project.id != SEED_PROJECT_ID))
        await session.execute(delete(Tenant).where(Tenant.id == OTHER_TENANT_ID))
        session.add(
            Tenant(
                id=OTHER_TENANT_ID,
                slug="ajena",
                name="Ajena",
                enabled_modules=["plan"],
                created_at=datetime.now(timezone.utc),
            )
        )
        await session.commit()

    # Se crea después del auditorio, así el auditorio sigue siendo el primer proyecto activo.
    async with seeded_session_factory() as session:
        await ReplaceSeedDataRepository(session).execute(
            DEMO_TENANT_ID, build_seed(SECOND_PROJECT_ID, "Bodega", {"E1"}), datetime.now(timezone.utc)
        )
    async with seeded_session_factory() as session:
        await ReplaceSeedDataRepository(session).execute(
            OTHER_TENANT_ID, build_seed(OTHER_TENANT_PROJECT_ID, "Obra ajena", set()), datetime.now(timezone.utc)
        )

    yield seeded_session_factory

    async with seeded_session_factory() as session:
        await session.execute(delete(Project).where(Project.tenant_id == DEMO_TENANT_ID, Project.id != SEED_PROJECT_ID))
        await session.execute(delete(Tenant).where(Tenant.id == OTHER_TENANT_ID))
        await session.commit()


def build_app(session_factory: async_sessionmaker[AsyncSession], principal: TenantPrincipalSchema) -> FastAPI:
    app = create_app()

    async def override_session():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    app.dependency_overrides[get_current_tenant_user] = lambda: principal
    # Sin lifespan: el almacenamiento no se usa en estas pruebas (no llegan a guardar fotos).
    app.state.storage_client = None
    return app


async def call(session_factory, method: str, path: str, principal: TenantPrincipalSchema = VIEWER, **kwargs):
    transport = httpx.ASGITransport(app=build_app(session_factory, principal))
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        return await client.request(method, f"{API}{path}", **kwargs)


class TestProjectIsolation:
    @pytest.mark.e2e
    async def test_lists_both_projects_of_the_tenant(self, two_projects):
        response = await call(two_projects, "GET", "/projects")

        assert response.status_code == 200
        assert [(item["id"], item["status"], item["cutoffDate"]) for item in response.json()] == [
            (SEED_PROJECT_ID, "activo", "2026-12-18"),
            (SECOND_PROJECT_ID, "activo", "2026-12-18"),
        ]

    @pytest.mark.e2e
    async def test_each_project_lists_only_its_own_evidences(self, two_projects):
        seed_evidences = await call(two_projects, "GET", f"/projects/{SEED_PROJECT_ID}/evidences")
        second_evidences = await call(two_projects, "GET", f"/projects/{SECOND_PROJECT_ID}/evidences")

        assert [item["id"] for item in seed_evidences.json()] == ["E1", "E2", "E3", "E4", "E5", "E6", "E7"]
        assert [item["id"] for item in second_evidences.json()] == ["E1"]

    @pytest.mark.e2e
    async def test_dashboards_do_not_mix_projects(self, two_projects):
        seed_dashboard = (await call(two_projects, "GET", f"/projects/{SEED_PROJECT_ID}/dashboard")).json()
        second_dashboard = (await call(two_projects, "GET", f"/projects/{SECOND_PROJECT_ID}/dashboard")).json()

        assert (seed_dashboard["plannedProgress"], seed_dashboard["actualProgress"]) == (59, 27)
        # En la bodega solo está verificada P01 (8%); sus pendientes no existen ahí.
        assert (second_dashboard["plannedProgress"], second_dashboard["actualProgress"]) == (59, 8)
        assert second_dashboard["statuses"]["P07"] == "pendiente"
        assert second_dashboard["statusNotes"] == {}

    @pytest.mark.e2e
    async def test_reports_do_not_mix_projects(self, two_projects):
        seed_report = (await call(two_projects, "GET", f"/projects/{SEED_PROJECT_ID}/report")).json()
        second_report = (await call(two_projects, "GET", f"/projects/{SECOND_PROJECT_ID}/report")).json()

        assert (seed_report["projectName"], len(seed_report["findings"])) == ("Auditorio (obra simulada)", 4)
        assert (second_report["projectName"], second_report["findings"]) == ("Bodega", [])
        assert [item["workItemId"] for item in second_report["backingEvidences"]] == ["P01"]

    @pytest.mark.e2e
    async def test_reviewing_e1_in_one_project_leaves_the_other_e1_untouched(self, two_projects):
        response = await call(
            two_projects,
            "PATCH",
            f"/projects/{SECOND_PROJECT_ID}/evidences/E1",
            json={"status": "rechazada", "rejectionReason": "Foto de otra obra"},
        )
        seed_evidences = await call(two_projects, "GET", f"/projects/{SEED_PROJECT_ID}/evidences")

        assert (response.status_code, response.json()["status"]) == (200, "rechazada")
        assert next(item for item in seed_evidences.json() if item["id"] == "E1")["status"] == "verificada"

    @pytest.mark.e2e
    async def test_reset_of_the_seed_replaces_only_its_own_project(self, two_projects):
        await call(
            two_projects,
            "PATCH",
            f"/projects/{SEED_PROJECT_ID}/evidences/E5",
            json={"status": "verificada"},
        )

        async with two_projects() as session:
            await ReplaceSeedDataRepository(session).execute(DEMO_TENANT_ID, load_seed_data(), datetime.now(timezone.utc))

        seed_dashboard = (await call(two_projects, "GET", f"/projects/{SEED_PROJECT_ID}/dashboard")).json()
        second_evidences = (await call(two_projects, "GET", f"/projects/{SECOND_PROJECT_ID}/evidences")).json()
        assert seed_dashboard["statuses"]["P07"] == "en_revision"
        assert [item["id"] for item in second_evidences] == ["E1"]


class TestOtherTenant:
    @pytest.mark.e2e
    @pytest.mark.parametrize(
        ("method", "path"),
        [
            ("GET", ""),
            ("GET", "/evidences"),
            ("GET", "/dashboard"),
            ("GET", "/report"),
            ("PATCH", "/evidences/E1"),
        ],
    )
    async def test_a_project_of_another_tenant_is_not_found(self, two_projects, method, path):
        kwargs = {"json": {"status": "verificada"}} if method == "PATCH" else {}

        response = await call(two_projects, method, f"/projects/{OTHER_TENANT_PROJECT_ID}{path}", **kwargs)

        assert response.status_code == 404

    @pytest.mark.e2e
    async def test_an_unknown_project_is_not_found(self, two_projects):
        response = await call(two_projects, "GET", "/projects/no-existe/dashboard")

        assert (response.status_code, response.json()["error"]) == (404, "No se encontró el proyecto")

    @pytest.mark.e2e
    async def test_the_other_tenant_only_lists_its_own_project(self, two_projects):
        principal = principal_for("mandante", "Ana", tenant_id=OTHER_TENANT_ID)

        response = await call(two_projects, "GET", "/projects", principal)

        assert [item["id"] for item in response.json()] == [OTHER_TENANT_PROJECT_ID]

    @pytest.mark.e2e
    async def test_patching_a_project_of_another_tenant_is_not_found(self, two_projects):
        response = await call(
            two_projects, "PATCH", f"/projects/{OTHER_TENANT_PROJECT_ID}", plan_manager("write"), json={"name": "X"}
        )

        assert response.status_code == 404


class TestDeprecatedRoutes:
    @pytest.mark.e2e
    @pytest.mark.parametrize(
        ("old_path", "new_path"),
        [
            ("/projects/current", f"/projects/{SEED_PROJECT_ID}"),
            ("/evidences", f"/projects/{SEED_PROJECT_ID}/evidences"),
            ("/evidences?status=pendiente&workItemId=P07", f"/projects/{SEED_PROJECT_ID}/evidences?status=pendiente&workItemId=P07"),
            ("/dashboard", f"/projects/{SEED_PROJECT_ID}/dashboard"),
            ("/report", f"/projects/{SEED_PROJECT_ID}/report"),
        ],
    )
    async def test_old_routes_answer_like_the_first_active_project(self, two_projects, old_path, new_path):
        old_response = await call(two_projects, "GET", old_path)
        new_response = await call(two_projects, "GET", new_path)

        assert old_response.status_code == 200
        assert old_response.json() == new_response.json()

    @pytest.mark.e2e
    async def test_old_dashboard_keeps_the_seed_numbers(self, two_projects):
        body = (await call(two_projects, "GET", "/dashboard")).json()

        assert (body["plannedProgress"], body["actualProgress"], body["deviationPoints"], body["deviationDays"]) == (
            59,
            27,
            -32,
            1.2,
        )

    @pytest.mark.e2e
    async def test_old_routes_are_marked_deprecated_in_openapi(self):
        paths = create_app().openapi()["paths"]

        assert paths[f"{API}/dashboard"]["get"]["deprecated"] is True
        assert paths[f"{API}/evidences/{{evidence_id}}"]["patch"]["deprecated"] is True
        assert paths[f"{API}/projects/current"]["get"]["deprecated"] is True
        assert "deprecated" not in paths[f"{API}/projects/{{project_id}}/dashboard"]["get"]

    @pytest.mark.e2e
    async def test_old_routes_are_404_when_the_tenant_has_no_active_project(self, two_projects):
        principal = principal_for("mandante", "Ana", tenant_id=OTHER_TENANT_ID)
        await call(two_projects, "PATCH", f"/projects/{OTHER_TENANT_PROJECT_ID}", plan_manager("write", "approve").model_copy(update={"tenant_id": OTHER_TENANT_ID}), json={"status": "archivado"})

        response = await call(two_projects, "GET", "/dashboard", principal)

        assert (response.status_code, response.json()["error"]) == (404, "No hay un proyecto activo")


class TestProjectLifecycle:
    @pytest.mark.e2e
    async def test_creates_a_draft_and_activates_it_with_plan_approve(self, two_projects):
        created = await call(two_projects, "POST", "/projects", plan_manager("write"), json={"name": "Torre B"})
        project_id = created.json()["id"]

        denied = await call(two_projects, "PATCH", f"/projects/{project_id}", plan_manager("write"), json={"status": "activo"})
        activated = await call(
            two_projects,
            "PATCH",
            f"/projects/{project_id}",
            plan_manager("write", "approve"),
            json={"status": "activo", "cutoffDate": "2027-01-10", "geofence": {"lat": -33.4, "lon": -70.6, "radiusM": 120}},
        )
        overview = await call(two_projects, "GET", f"/projects/{project_id}")

        assert (created.status_code, created.json()["status"], created.json()["cutoffDate"]) == (201, "borrador", None)
        assert denied.status_code == 403
        assert (activated.status_code, activated.json()["status"]) == (200, "activo")
        assert (overview.json()["today"], overview.json()["zones"], overview.json()["workItems"]) == ("2027-01-10", [], [])

    @pytest.mark.e2e
    async def test_creating_a_project_needs_plan_write(self, two_projects):
        response = await call(two_projects, "POST", "/projects", json={"name": "Torre B"})

        assert response.status_code == 403

    @pytest.mark.e2e
    async def test_a_new_project_does_not_change_the_default_of_the_old_routes(self, two_projects):
        created = await call(two_projects, "POST", "/projects", plan_manager("write"), json={"name": "Torre C"})
        await call(
            two_projects, "PATCH", f"/projects/{created.json()['id']}", plan_manager("write", "approve"), json={"status": "activo"}
        )

        overview = (await call(two_projects, "GET", "/projects/current")).json()

        assert overview["project"]["id"] == SEED_PROJECT_ID


class TestProjectCards:
    @pytest.mark.e2e
    async def test_the_list_brings_progress_and_work_item_count_for_the_cards(self, two_projects):
        response = await call(two_projects, "GET", "/projects")

        seed_card = response.json()[0]
        assert {key: seed_card[key] for key in ("workItemCount", "actualProgress", "plannedProgress", "today")} == {
            "workItemCount": 15,
            "actualProgress": 27.0,
            "plannedProgress": 59.0,
            "today": "2026-12-18",
        }

    @pytest.mark.e2e
    async def test_a_new_project_keeps_its_address_and_dates(self, two_projects):
        created = await call(
            two_projects,
            "POST",
            "/projects",
            plan_manager("write"),
            json={"name": "Teatro Norte", "address": "Av. Matta 123", "startDate": "2027-01-05", "endDate": "2027-06-30"},
        )
        cards = (await call(two_projects, "GET", "/projects")).json()

        new_card = next(card for card in cards if card["id"] == created.json()["id"])
        assert (new_card["status"], new_card["address"], new_card["startDate"], new_card["endDate"]) == (
            "borrador", "Av. Matta 123", "2027-01-05", "2027-06-30"
        )
        assert (new_card["workItemCount"], new_card["actualProgress"]) == (0, 0.0)


class TestArchivedProject:
    @pytest.mark.e2e
    async def test_an_archived_project_does_not_take_new_evidences(self, two_projects):
        archived = await call(
            two_projects, "PATCH", f"/projects/{SECOND_PROJECT_ID}", plan_manager("write", "approve"), json={"status": "archivado"}
        )

        response = await call(
            two_projects,
            "POST",
            f"/projects/{SECOND_PROJECT_ID}/evidences",
            principal_for("auditor", "Nico"),
            data={
                "workItemId": "P04",
                "result": "cumple",
                "criteriaMet": "[]",
                "comment": "",
                "photosMeta": '[{"hash": "aa", "lat": -33.4, "lon": -70.5, "capturedAt": "2026-12-18T10:00:00.000Z"}]',
            },
            files=[("photos", ("a.jpg", b"bytes", "image/jpeg"))],
        )

        assert archived.status_code == 200
        assert response.status_code == 409
        assert "archivado" in response.json()["error"]
