"""Láminas de un proyecto: subir planta y capas, dibujar recintos y ubicar partidas en ellos."""

import pytest

from src.core.guards.tests.role_headers_support import principal_for
from src.shared.helpers.imports.tests.workbook_support import build_budget_workbook, build_gantt_workbook
from src.shared.helpers.plans.tests.drawing_support import build_dxf, build_pdf
from test.e2e.project.test_projects_e2e import call, plan_manager

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
WRITER = plan_manager("write")
APPROVER = plan_manager("write", "approve")
RECT = {"left": 10, "top": 10, "width": 20, "height": 30}


async def create_draft(factory) -> str:
    created = await call(factory, "POST", "/projects", WRITER, json={"name": "Edificio Mirador Los Aromos"})
    return created.json()["id"]


async def upload_sheet(factory, project_id: str, filename="ARQ-01.dxf", data=None, levels="2,3,4", page=None):
    form = {"name": "Planta tipo", "code": "ARQ-01", "levels": levels}
    if page:
        form["page"] = str(page)
    return await call(
        factory,
        "POST",
        f"/projects/{project_id}/sheets",
        WRITER,
        data=form,
        files={"file": (filename, data or build_dxf(), "application/octet-stream")},
    )


class TestPlanSheets:
    @pytest.mark.e2e
    async def test_a_dxf_sheet_proposes_its_zones_and_keeps_the_floors(self, two_projects):
        project_id = await create_draft(two_projects)

        response = await upload_sheet(two_projects, project_id, levels="4,2,3,3")
        sheets = await call(two_projects, "GET", f"/projects/{project_id}/sheets")
        documents = await call(two_projects, "GET", f"/projects/{project_id}/documents")

        assert response.status_code == 201
        sheet = sheets.json()[0]
        assert (sheet["name"], sheet["code"], sheet["levels"]) == ("Planta tipo", "ARQ-01", [2, 3, 4])
        assert [zone["name"] for zone in sheet["proposedZones"]] == ["DEPTO X01", "PASILLO", "DEPTO X02"]
        assert sheet["imageUrl"].startswith("/api/files/")
        assert [(item["filename"], item["docType"]) for item in documents.json()] == [("ARQ-01.dxf", "plano")]

    @pytest.mark.e2e
    async def test_renders_the_chosen_pdf_page_and_rejects_a_missing_one(self, two_projects):
        project_id = await create_draft(two_projects)

        second = await upload_sheet(two_projects, project_id, "planos.pdf", build_pdf(2), page=2)
        missing = await upload_sheet(two_projects, project_id, "planos.pdf", build_pdf(2), page=3)

        assert (second.status_code, second.json()["sourcePage"], second.json()["width"]) == (201, 2, 2400)
        assert missing.status_code == 400
        assert "no existe la página 3" in missing.json()["error"]

    @pytest.mark.e2e
    async def test_rejects_files_that_cannot_be_a_sheet(self, two_projects):
        project_id = await create_draft(two_projects)

        response = await upload_sheet(two_projects, project_id, "presupuesto.xlsx", build_budget_workbook())

        assert response.status_code == 400

    @pytest.mark.e2e
    async def test_draws_zones_adds_a_layer_and_places_a_work_item_in_a_zone(self, two_projects):
        project_id = await create_draft(two_projects)
        sheet = (await upload_sheet(two_projects, project_id)).json()
        await call(
            two_projects,
            "POST",
            f"/projects/{project_id}/imports",
            WRITER,
            files=[("files", ("Programa.xlsx", build_gantt_workbook(), XLSX))],
        )
        proposal = (await call(two_projects, "GET", f"/projects/{project_id}/imports/proposal", WRITER)).json()
        await call(
            two_projects,
            "POST",
            f"/projects/{project_id}/imports/apply",
            WRITER,
            json={"project": proposal["project"], "workItems": proposal["workItems"]},
        )

        zones = await call(
            two_projects,
            "PUT",
            f"/projects/{project_id}/sheets/{sheet['id']}/zones",
            WRITER,
            json={"zones": [{"name": zone["name"], "floorPlan": zone["floorPlan"]} for zone in sheet["proposedZones"]]},
        )
        layer = await call(
            two_projects,
            "POST",
            f"/projects/{project_id}/sheets/{sheet['id']}/layers",
            WRITER,
            data={"name": "Eléctrica", "discipline": "electrica"},
            files={"file": ("ELE-01.dxf", build_dxf(), "application/octet-stream")},
        )
        zone_id = zones.json()["zones"][0]["id"]
        assigned = await call(
            two_projects, "PATCH", f"/projects/{project_id}/work-items/P001/zone", WRITER, json={"zoneId": zone_id}
        )
        overview = (await call(two_projects, "GET", f"/projects/{project_id}")).json()
        listed = (await call(two_projects, "GET", f"/projects/{project_id}/sheets")).json()[0]

        assert zones.status_code == 200
        assert zones.json()["proposedZones"] == []
        assert layer.status_code == 201 and layer.json()["discipline"] == "electrica"
        assert (assigned.status_code, assigned.json()["zoneId"]) == (200, zone_id)
        assert {zone["sheetId"] for zone in overview["zones"]} == {sheet["id"]}
        assert next(item for item in overview["workItems"] if item["id"] == "P001")["zoneId"] == zone_id
        assert [item["name"] for item in listed["layers"]] == ["Eléctrica"]

        # Un recinto con partidas no se borra, ni la lámina que lo tiene.
        kept = [zone for zone in zones.json()["zones"] if zone["id"] != zone_id]
        refused = await call(two_projects, "PUT", f"/projects/{project_id}/sheets/{sheet['id']}/zones", WRITER, json={"zones": kept})
        refused_sheet = await call(two_projects, "DELETE", f"/projects/{project_id}/sheets/{sheet['id']}", WRITER)
        assert (refused.status_code, refused_sheet.status_code) == (409, 409)

        await call(two_projects, "PATCH", f"/projects/{project_id}/work-items/P001/zone", WRITER, json={"zoneId": None})
        deleted_layer = await call(
            two_projects, "DELETE", f"/projects/{project_id}/sheets/{sheet['id']}/layers/{layer.json()['id']}", WRITER
        )
        deleted = await call(two_projects, "DELETE", f"/projects/{project_id}/sheets/{sheet['id']}", WRITER)
        assert (deleted_layer.status_code, deleted.status_code) == (204, 204)
        assert (await call(two_projects, "GET", f"/projects/{project_id}")).json()["zones"] == []

    @pytest.mark.e2e
    async def test_saving_without_zones_keeps_the_proposed_zones(self, two_projects):
        project_id = await create_draft(two_projects)
        sheet = (await upload_sheet(two_projects, project_id)).json()

        saved = await call(two_projects, "PUT", f"/projects/{project_id}/sheets/{sheet['id']}/zones", WRITER, json={"zones": []})

        assert saved.status_code == 200
        assert saved.json()["proposedZones"] == sheet["proposedZones"]
        assert sheet["proposedZones"] != []

    @pytest.mark.e2e
    async def test_renames_and_changes_the_floors_of_a_sheet(self, two_projects):
        project_id = await create_draft(two_projects)
        sheet = (await upload_sheet(two_projects, project_id)).json()

        response = await call(
            two_projects,
            "PATCH",
            f"/projects/{project_id}/sheets/{sheet['id']}",
            WRITER,
            json={"name": "Planta tipo pisos 2 al 14", "levels": list(range(14, 1, -1))},
        )

        assert response.status_code == 200
        assert (response.json()["name"], response.json()["levels"]) == ("Planta tipo pisos 2 al 14", list(range(2, 15)))

    @pytest.mark.e2e
    async def test_rejects_a_zone_outside_the_sheet(self, two_projects):
        project_id = await create_draft(two_projects)
        sheet = (await upload_sheet(two_projects, project_id)).json()

        response = await call(
            two_projects,
            "PUT",
            f"/projects/{project_id}/sheets/{sheet['id']}/zones",
            WRITER,
            json={"zones": [{"name": "Afuera", "floorPlan": {**RECT, "left": 95}}]},
        )

        assert (response.status_code, response.json()["error"]) == (400, "El recinto «Afuera» queda fuera de la lámina")

    @pytest.mark.e2e
    async def test_an_archived_project_keeps_its_sheets(self, two_projects):
        project_id = await create_draft(two_projects)
        await call(two_projects, "PATCH", f"/projects/{project_id}", APPROVER, json={"status": "archivado"})

        response = await upload_sheet(two_projects, project_id)

        assert response.status_code == 409

    @pytest.mark.e2e
    async def test_uploading_a_sheet_needs_plan_write_and_reading_needs_plan_read(self, two_projects):
        project_id = await create_draft(two_projects)

        upload = await call(
            two_projects,
            "POST",
            f"/projects/{project_id}/sheets",
            principal_for("mandante", "Ana"),
            data={"name": "Planta"},
            files={"file": ("ARQ-01.dxf", build_dxf(), "application/octet-stream")},
        )
        listed = await call(two_projects, "GET", f"/projects/{project_id}/sheets", principal_for("mandante", "Ana"))

        assert upload.status_code == 403
        assert (listed.status_code, listed.json()) == (200, [])
