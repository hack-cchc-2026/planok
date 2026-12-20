"""Importar un proyecto desde su presupuesto y su Gantt: subir, revisar la propuesta, aplicar y activar."""

import pytest

from src.core.guards.tests.role_headers_support import principal_for
from src.shared.helpers.imports.tests.workbook_support import build_budget_workbook, build_gantt_workbook
from test.e2e.project.test_projects_e2e import call, plan_manager

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
WRITER = plan_manager("write")
APPROVER = plan_manager("write", "approve")
BUDGET_READER = WRITER.model_copy(update={"permissions": {**WRITER.permissions, "budget": ["read"]}})


async def create_draft(factory) -> str:
    created = await call(factory, "POST", "/projects", WRITER, json={"name": "Edificio Mirador Los Aromos"})
    return created.json()["id"]


async def upload_workbooks(factory, project_id: str):
    return await call(
        factory,
        "POST",
        f"/projects/{project_id}/imports",
        WRITER,
        files=[
            ("files", ("Presupuesto Mirador.xlsx", build_budget_workbook(), XLSX)),
            ("files", ("Programa de obra.xlsx", build_gantt_workbook(), XLSX)),
        ],
    )


class TestProjectImport:
    @pytest.mark.e2e
    async def test_uploads_and_recognizes_the_budget_and_the_gantt(self, two_projects):
        project_id = await create_draft(two_projects)

        response = await upload_workbooks(two_projects, project_id)
        documents = await call(two_projects, "GET", f"/projects/{project_id}/documents")

        assert response.status_code == 201
        assert [(item["filename"], item["docType"]) for item in response.json()] == [
            ("Presupuesto Mirador.xlsx", "presupuesto"),
            ("Programa de obra.xlsx", "gantt"),
        ]
        assert sorted(item["docType"] for item in documents.json()) == ["gantt", "presupuesto"]

    @pytest.mark.e2e
    async def test_proposes_work_items_with_weights_that_sum_100_and_the_cutoff_date(self, two_projects):
        project_id = await create_draft(two_projects)
        await upload_workbooks(two_projects, project_id)

        proposal = (await call(two_projects, "GET", f"/projects/{project_id}/imports/proposal", BUDGET_READER)).json()

        assert proposal["weightSumBp"] == 10_000
        assert (proposal["paymentItemCount"], proposal["controlItemCount"]) == (7, 2)
        assert proposal["project"]["cutoffDate"] == "2027-12-15"
        assert proposal["project"]["name"] == "Edificio Mirador Los Aromos"
        assert proposal["budget"]["directCost"] == 2000
        assert any("deshabilitado" in warning["message"] for warning in proposal["warnings"]) is False

    @pytest.mark.e2e
    async def test_applies_the_proposal_and_the_dashboard_uses_it_after_activating(self, two_projects):
        project_id = await create_draft(two_projects)
        await upload_workbooks(two_projects, project_id)
        proposal = (await call(two_projects, "GET", f"/projects/{project_id}/imports/proposal", WRITER)).json()

        applied = await call(
            two_projects,
            "POST",
            f"/projects/{project_id}/imports/apply",
            WRITER,
            # Sin ficha no hay dirección: se escribe, como en el portal, para ubicar la obra y poder activarla.
            json={"project": {**proposal["project"], "address": "Av. Apoquindo 3000, Las Condes"}, "workItems": proposal["workItems"]},
        )
        activated = await call(two_projects, "PATCH", f"/projects/{project_id}", APPROVER, json={"status": "activo"})
        overview = (await call(two_projects, "GET", f"/projects/{project_id}")).json()
        dashboard = (await call(two_projects, "GET", f"/projects/{project_id}/dashboard")).json()

        assert applied.status_code == 200
        assert (applied.json()["status"], applied.json()["contract"]["overheadPct"]) == ("borrador", 13)
        assert activated.status_code == 200
        assert len(overview["workItems"]) == 9
        assert overview["today"] == "2027-12-15"
        first = overview["workItems"][0]
        assert (first["edtCode"], first["zoneId"], first["kind"], first["chapter"]) == ("1.1", None, "pago", "OBRAS PRELIMINARES")
        # A la fecha de corte terminaron 1.1, 1.2, 2.1, 2.2, 2.3 y 3.1: 750 + 750 + 2000 × 3 + 625 puntos base.
        assert dashboard["plannedProgress"] == 81.25

    @pytest.mark.e2e
    async def test_hides_the_amounts_from_who_does_not_see_the_budget(self, two_projects):
        project_id = await create_draft(two_projects)
        await upload_workbooks(two_projects, project_id)

        proposal = (await call(two_projects, "GET", f"/projects/{project_id}/imports/proposal", WRITER)).json()

        assert proposal["budget"]["directCost"] is None
        assert {chapter["directCost"] for chapter in proposal["budget"]["chapters"]} == {None}
        assert [chapter["name"] for chapter in proposal["budget"]["chapters"]][0] == "OBRAS PRELIMINARES"
        assert proposal["weightSumBp"] == 10_000

    @pytest.mark.e2e
    async def test_rejects_weights_that_do_not_sum_100(self, two_projects):
        project_id = await create_draft(two_projects)
        await upload_workbooks(two_projects, project_id)
        proposal = (await call(two_projects, "GET", f"/projects/{project_id}/imports/proposal", WRITER)).json()
        proposal["workItems"][0]["weightBp"] += 1

        response = await call(
            two_projects,
            "POST",
            f"/projects/{project_id}/imports/apply",
            WRITER,
            json={"project": proposal["project"], "workItems": proposal["workItems"]},
        )

        assert (response.status_code, response.json()["error"]) == (400, "Los pesos de las partidas de pago deben sumar 100 %")

    @pytest.mark.e2e
    async def test_only_a_draft_takes_documents(self, two_projects):
        response = await upload_workbooks(two_projects, "auditorium")

        assert response.status_code == 409

    @pytest.mark.e2e
    async def test_uploading_needs_plan_write(self, two_projects):
        project_id = await create_draft(two_projects)

        response = await call(
            two_projects,
            "POST",
            f"/projects/{project_id}/imports",
            principal_for("mandante", "Ana"),
            files=[("files", ("Presupuesto.xlsx", build_budget_workbook(), XLSX))],
        )

        assert response.status_code == 403

    @pytest.mark.e2e
    async def test_documents_can_be_listed_by_project(self, two_projects):
        project_id = await create_draft(two_projects)
        await upload_workbooks(two_projects, project_id)

        mine = await call(two_projects, "GET", f"/documents?projectId={project_id}")
        others = await call(two_projects, "GET", "/documents?projectId=bodega")

        assert len(mine.json()) == 2
        assert others.json() == []
