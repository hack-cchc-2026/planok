"""Después de guardar la importación: lámina con el plano cargado, partidas en sus recintos y criterios de calidad."""

import io

import ezdxf
import pytest

from src.modules.project_import.routes import arrange_plan_router
from src.shared.helpers.imports.tests.workbook_support import build_budget_workbook, build_gantt_workbook
from test.e2e.project.test_projects_e2e import call, plan_manager

XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
WRITER = plan_manager("write")
ROOMS = [("HALL ACCESO", (0, 0, 10, 10)), ("SALA PLATEA", (10, 0, 30, 10)), ("SALA ESCENARIO", (30, 0, 40, 10))]
WORK_ITEMS = [
    ("A1", "Puertas de acceso principal", 2000),
    ("A2", "Luminarias de platea", 3000),
    ("A3", "Pantalla de proyección", 3000),
    ("A4", "Trazado y niveles", 2000),
]


def build_event_center_dxf() -> bytes:
    document = ezdxf.new()
    modelspace = document.modelspace()
    for layer in ("A-EJES", "A-TEXTO", "A-MURO-HA"):
        document.layers.add(layer)
    for x in (0, 10, 30, 40):
        modelspace.add_line((x, -1), (x, 11), dxfattribs={"layer": "A-EJES"})
    for y in (0, 10):
        modelspace.add_line((-1, y), (41, y), dxfattribs={"layer": "A-EJES"})
    for name, (x0, y0, x1, y1) in ROOMS:
        modelspace.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs={"layer": "A-MURO-HA"})
        modelspace.add_text(f"{name} · 50,0 m²", height=0.5, dxfattribs={"layer": "A-TEXTO", "insert": (x0 + 1, 5)})
    stream = io.StringIO()
    document.write(stream)
    return stream.getvalue().encode("utf-8")


async def draft_with_work_items(factory, with_plan: bool = True) -> str:
    created = await call(factory, "POST", "/projects", WRITER, json={"name": "Centro de eventos"})
    project_id = created.json()["id"]
    files = [
        ("files", ("Presupuesto.xlsx", build_budget_workbook(), XLSX)),
        ("files", ("Programa de obra.xlsx", build_gantt_workbook(), XLSX)),
    ]
    doc_types = ["presupuesto", "gantt"]
    if with_plan:
        files.append(("files", ("A-101 Planta primer nivel.dxf", build_event_center_dxf(), "application/octet-stream")))
        doc_types.append("plano")
    await call(factory, "POST", f"/projects/{project_id}/imports", WRITER, files=files, data={"docTypes": doc_types})
    proposal = (await call(factory, "GET", f"/projects/{project_id}/imports/proposal", WRITER)).json()
    template = proposal["workItems"][0]
    items = [
        {**template, "id": item_id, "name": name, "weightBp": weight, "kind": "pago", "level": None, "chapter": "OBRA GRUESA"}
        for item_id, name, weight in WORK_ITEMS
    ]
    applied = await call(
        factory,
        "POST",
        f"/projects/{project_id}/imports/apply",
        WRITER,
        json={"project": proposal["project"], "workItems": items},
    )
    assert applied.status_code == 200
    return project_id


async def read_work_items(factory, project_id: str) -> dict:
    overview = (await call(factory, "GET", f"/projects/{project_id}", WRITER)).json()
    return {item["id"]: item for item in overview["workItems"]}


class FakeLlm:
    def __init__(self, replies: list[str]):
        self.replies = replies
        self.requests: list[str] = []

    async def converse(self, system, messages, tools, max_tokens):
        self.requests.append(messages[0]["content"][0]["text"])
        return {"message": {"content": [{"text": self.replies[len(self.requests) - 1]}]}}


class TestArrangePlanAfterImport:
    @pytest.mark.e2e
    async def test_creates_the_sheet_with_the_plan_and_assigns_work_items_by_rules(self, two_projects, monkeypatch):
        monkeypatch.setattr(arrange_plan_router, "is_tenant_llm_ready", lambda tenant: False)
        project_id = await draft_with_work_items(two_projects)

        response = await call(two_projects, "POST", f"/projects/{project_id}/imports/arrange-plan", WRITER)
        sheets = (await call(two_projects, "GET", f"/projects/{project_id}/sheets", WRITER)).json()
        zones = {zone["id"]: zone["name"] for zone in sheets[0]["zones"]}
        items = await read_work_items(two_projects, project_id)

        result = response.json()
        assert response.status_code == 200
        assert (result["zones"], result["assigned"], result["unassigned"], result["usedModel"]) == (3, 3, 1, False)
        assert [zones.get(items[item_id]["zoneId"]) for item_id, _, _ in WORK_ITEMS] == [
            "HALL ACCESO", "SALA PLATEA", "SALA ESCENARIO", None
        ]
        assert any("asistente no está configurado" in warning for warning in result["warnings"])

    @pytest.mark.e2e
    async def test_running_it_twice_does_not_duplicate_the_sheet(self, two_projects, monkeypatch):
        monkeypatch.setattr(arrange_plan_router, "is_tenant_llm_ready", lambda tenant: False)
        project_id = await draft_with_work_items(two_projects)

        await call(two_projects, "POST", f"/projects/{project_id}/imports/arrange-plan", WRITER)
        second = await call(two_projects, "POST", f"/projects/{project_id}/imports/arrange-plan", WRITER)
        sheets = (await call(two_projects, "GET", f"/projects/{project_id}/sheets", WRITER)).json()

        assert (len(sheets), second.json()["assigned"]) == (1, 0)

    @pytest.mark.e2e
    async def test_without_a_plan_it_warns_and_leaves_work_items_without_room(self, two_projects, monkeypatch):
        monkeypatch.setattr(arrange_plan_router, "is_tenant_llm_ready", lambda tenant: False)
        project_id = await draft_with_work_items(two_projects, with_plan=False)

        response = await call(two_projects, "POST", f"/projects/{project_id}/imports/arrange-plan", WRITER)

        result = response.json()
        assert (result["sheetId"], result["assigned"], result["unassigned"]) == (None, 0, 4)
        assert any("No hay un plano cargado" in warning for warning in result["warnings"])

    @pytest.mark.e2e
    async def test_the_model_places_doubtful_work_items_and_writes_criteria_marked_as_ai(self, two_projects, monkeypatch):
        llm = FakeLlm(
            [
                '{"assignments": [{"workItemId": "A4", "zoneId": "NO-EXISTE"}]}',
                '{"criteria": [{"workItemId": "A2", "texts": ["Fijas al cielo", "Sin luminarias quebradas"]}, {"workItemId": "ZZ", "texts": ["No existe"]}]}',
            ]
        )
        monkeypatch.setattr(arrange_plan_router, "is_tenant_llm_ready", lambda tenant: True)
        monkeypatch.setattr(arrange_plan_router, "get_llm_client_for_tenant", lambda tenant: llm)
        project_id = await draft_with_work_items(two_projects)

        response = await call(two_projects, "POST", f"/projects/{project_id}/imports/arrange-plan", WRITER)
        items = await read_work_items(two_projects, project_id)

        result = response.json()
        assert (result["assigned"], result["assignedByModel"], result["unassigned"]) == (3, 0, 1)
        assert (result["workItemsWithNewCriteria"], result["usedModel"]) == (1, True)
        assert items["A2"]["criteria"] == ["Fijas al cielo", "Sin luminarias quebradas"]
        assert items["A2"]["criteriaSources"] == {"Fijas al cielo": "Sugerido por IA", "Sin luminarias quebradas": "Sugerido por IA"}
        assert "Trazado y niveles" in llm.requests[0]


class TestSpecialtyLayers:
    @pytest.mark.e2e
    async def test_adds_the_uploaded_specialty_drawings_as_layers_once(self, two_projects, monkeypatch):
        monkeypatch.setattr(arrange_plan_router, "is_tenant_llm_ready", lambda tenant: False)
        project_id = await draft_with_work_items(two_projects)
        await call(
            two_projects,
            "POST",
            f"/projects/{project_id}/imports",
            WRITER,
            files=[("files", ("ELE-01 Instalación eléctrica.dxf", build_event_center_dxf(), "application/octet-stream"))],
            data={"docTypes": ["especialidad"]},
        )

        first = await call(two_projects, "POST", f"/projects/{project_id}/imports/arrange-plan", WRITER)
        second = await call(two_projects, "POST", f"/projects/{project_id}/imports/arrange-plan", WRITER)
        sheets = (await call(two_projects, "GET", f"/projects/{project_id}/sheets", WRITER)).json()

        assert (first.json()["layers"], second.json()["layers"]) == (1, 0)
        assert [(layer["name"], layer["discipline"]) for layer in sheets[0]["layers"]] == [
            ("ELE-01 Instalación eléctrica", "electrica")
        ]
