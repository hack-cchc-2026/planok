"""Criterios de revisión desde las especialidades: proponer, revisar y aceptar en las partidas, contra la base."""

from datetime import datetime, timezone
from unittest.mock import MagicMock
from uuid import uuid4

import pytest
from sqlalchemy import select

from src.core.guards.tests.role_headers_support import principal_for
from src.modules.agent_tools.services.tool_registry import TOOLS_BY_NAME, ToolContext, parse_tool_input
from src.modules.criteria.routes import generate_criteria_proposals_router
from src.modules.tenant_user.models.tenant_user_model import TenantUser
from src.modules.tenant_user.models.tenant_user_permission_model import TenantUserPermission
from src.shared.constants.tenant_constants import DEMO_TENANT_ID
from src.shared.helpers.tenant_user.build_tenant_principal_helper import build_tenant_principal
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.shared.helpers.criteria.tests.mirador_drawings_support import (
    build_electrical,
    build_floor_gantt,
    build_plumbing,
    build_section,
    build_single_line,
    build_structure,
)
from src.shared.helpers.plans.tests.drawing_support import build_pdf
from test.e2e.plan_sheet.test_plan_sheets_e2e import APPROVER, WRITER, XLSX, create_draft, upload_sheet
from test.e2e.project.test_projects_e2e import call

READER = principal_for("mandante", "Ana")
DXF = "application/octet-stream"


async def mirador_project(factory, layers=True, references=True) -> tuple[str, str]:
    """Borrador con la planta tipo de los pisos 2 y 3, sus partidas por piso, las capas y los planos de referencia."""
    project_id = await create_draft(factory)
    sheet = (await upload_sheet(factory, project_id, levels="2,3")).json()
    await call(factory, "POST", f"/projects/{project_id}/imports", WRITER, files=[("files", ("Programa.xlsx", build_floor_gantt(), XLSX))])
    proposal = (await call(factory, "GET", f"/projects/{project_id}/imports/proposal", WRITER)).json()
    await call(
        factory,
        "POST",
        f"/projects/{project_id}/imports/apply",
        WRITER,
        json={"project": proposal["project"], "workItems": proposal["workItems"]},
    )
    if layers:
        for name, discipline, filename, data in (
            ("Eléctrica", "electrica", "ELE-01_Planta_Electrica.dxf", build_electrical()),
            ("Sanitaria", "sanitaria", "SAN-01_Planta_Sanitaria.dxf", build_plumbing()),
            ("Estructura", "estructura", "EST-01_Planta_Estructura.dxf", build_structure()),
        ):
            await call(
                factory,
                "POST",
                f"/projects/{project_id}/sheets/{sheet['id']}/layers",
                WRITER,
                data={"name": name, "discipline": discipline},
                files={"file": (filename, data, DXF)},
            )
    if references:
        await call(
            factory,
            "POST",
            f"/projects/{project_id}/imports",
            WRITER,
            files=[("files", ("ELE-02_Unilineal.dxf", build_single_line(), DXF)), ("files", ("ARQ-03_Corte.dxf", build_section(), DXF))],
        )
    return project_id, sheet["id"]


async def work_items(factory, project_id: str) -> dict[str, dict]:
    overview = (await call(factory, "GET", f"/projects/{project_id}")).json()
    return {item["name"]: item for item in overview["workItems"]}


def path(project_id: str, suffix: str = "") -> str:
    return f"/projects/{project_id}/criteria-proposals{suffix}"


async def field_auditor(factory) -> TenantPrincipalSchema:
    """El enlace de captura vuelve a leer a la persona en la base: se crea una de verdad con permiso de evidencias."""
    async with factory() as session:
        session.add(
            TenantUser(
                id=str(uuid4()),
                tenant_id=DEMO_TENANT_ID,
                email="terreno@demo.probee.cl",
                name="Tomás Terreno",
                password_hash="-",
                is_active=True,
                created_at=datetime.now(timezone.utc),
                permissions=[TenantUserPermission(module="plan", action="read"), TenantUserPermission(module="evidence", action="write")],
            )
        )
        await session.commit()
        user = (await session.execute(select(TenantUser).where(TenantUser.email == "terreno@demo.probee.cl"))).unique().scalar_one()
        return build_tenant_principal(user)


class FakeLlm:
    def __init__(self, reply: str):
        self.reply = reply
        self.requests: list[str] = []

    async def converse(self, system, messages, tools, max_tokens):
        self.requests.append(messages[0]["content"][0]["text"])
        return {"message": {"content": [{"text": self.reply}]}}


class TestCriteriaProposals:
    @pytest.mark.e2e
    async def test_proposes_by_floor_and_discipline_without_touching_activities_or_weights(self, two_projects):
        project_id, sheet_id = await mirador_project(two_projects)
        before = await work_items(two_projects, project_id)

        response = await call(two_projects, "POST", path(project_id), WRITER, json={"sheetId": sheet_id, "useModel": False})
        after = await work_items(two_projects, project_id)
        floor_2 = await call(two_projects, "GET", path(project_id), READER, params={"level": 2, "discipline": "electrica"})

        assert response.status_code == 201
        result = response.json()
        # 4 eléctricos + 4 sanitarios + 4 de estructura por piso, 2 del unilineal y 1 nivel del corte, en 2 pisos.
        assert (result["created"], result["byRules"], result["byModel"], result["usedModel"]) == (30, 30, 0, False)
        assert {(item["workItemName"], item["status"], item["method"]) for item in result["proposals"] if item["level"] == 2} >= {
            ("Instalaciones embutidas (sanitarias, eléctricas, gas) piso 2", "propuesto", "reglas"),
            ("Ventanas, puertas, muebles y artefactos piso 2", "propuesto", "reglas"),
            ("Obra gruesa piso 2 (muros + losa)", "propuesto", "reglas"),
            ("Pisos, quincallería y aseo piso 2", "propuesto", "reglas"),
        }
        assert [item["text"] for item in floor_2.json()] == [
            "8 tableros TD-01 a TD-08 instalados y rotulados según ELE-01",
            "12 centros de alumbrado instalados según ELE-01",
            "10 enchufes instalados según ELE-01",
            "Canalización embutida completa según ELE-01",
            "Circuitos C1 a C3 rotulados en cada tablero según unilineal ELE-02",
            "Automáticos y diferenciales de 30 mA según el cuadro de cargas de ELE-02",
        ]
        assert floor_2.json()[0]["sourceRef"] == "ELE-01 · EL-TABL"
        assert {name: (item["weightBp"], item["criteria"]) for name, item in after.items()} == {
            name: (item["weightBp"], item["criteria"]) for name, item in before.items()
        }

        again = await call(two_projects, "POST", path(project_id), WRITER, json={"useModel": False})
        assert (again.json()["created"], again.json()["repeated"]) == (0, 30)

    @pytest.mark.e2e
    async def test_accepts_edits_and_discards_and_never_duplicates_a_criterion(self, two_projects):
        project_id, _ = await mirador_project(two_projects)
        await call(two_projects, "POST", path(project_id), WRITER, json={"useModel": False})
        proposals = (await call(two_projects, "GET", path(project_id), params={"level": 2, "discipline": "electrica"})).json()
        boards, lights, outlets = proposals[0], proposals[1], proposals[2]

        edited = await call(two_projects, "PATCH", path(project_id, f"/{lights['id']}"), WRITER, json={"text": "12 centros de alumbrado LED según ELE-01"})
        accepted = await call(two_projects, "POST", path(project_id, "/accept"), WRITER, json={"ids": [boards["id"], lights["id"], boards["id"]]})
        twice = await call(two_projects, "POST", path(project_id, "/accept"), WRITER, json={"ids": [boards["id"]]})
        discarded = await call(two_projects, "POST", path(project_id, "/discard"), WRITER, json={"ids": [outlets["id"], boards["id"]]})
        not_editable = await call(two_projects, "PATCH", path(project_id, f"/{boards['id']}"), WRITER, json={"text": "Otro texto"})
        item = (await work_items(two_projects, project_id))["Instalaciones embutidas (sanitarias, eléctricas, gas) piso 2"]
        listed = {proposal["id"]: proposal["status"] for proposal in (await call(two_projects, "GET", path(project_id))).json()}

        assert (edited.status_code, edited.json()["text"]) == (200, "12 centros de alumbrado LED según ELE-01")
        assert ([proposal["status"] for proposal in accepted.json()["proposals"]], accepted.json()["skipped"]) == (["aceptado", "aceptado"], 0)
        assert (twice.json()["proposals"], twice.json()["skipped"]) == ([], 1)
        assert ([proposal["id"] for proposal in discarded.json()["proposals"]], discarded.json()["skipped"]) == ([outlets["id"]], 1)
        assert not_editable.status_code == 409
        assert item["criteria"] == [
            "8 tableros TD-01 a TD-08 instalados y rotulados según ELE-01",
            "12 centros de alumbrado LED según ELE-01",
        ]
        assert item["criteriaSources"] == {
            "8 tableros TD-01 a TD-08 instalados y rotulados según ELE-01": "ELE-01 · EL-TABL",
            "12 centros de alumbrado LED según ELE-01": "ELE-01 · EL-ALUMB",
        }
        assert (listed[boards["id"]], listed[outlets["id"]]) == ("aceptado", "descartado")
        assert accepted.json()["proposals"][0]["reviewedBy"] == WRITER.name

        # Un descartado se puede aceptar después; aceptarlo no repite el criterio.
        late = await call(two_projects, "POST", path(project_id, "/accept"), WRITER, json={"ids": [outlets["id"]]})
        item = (await work_items(two_projects, project_id))["Instalaciones embutidas (sanitarias, eléctricas, gas) piso 2"]
        assert late.json()["proposals"][0]["status"] == "aceptado"
        assert item["criteria"][-1] == "10 enchufes instalados según ELE-01"

    @pytest.mark.e2e
    async def test_the_model_adds_criteria_from_the_notes_and_invalid_ones_are_dropped(self, two_projects, monkeypatch):
        project_id, _ = await mirador_project(two_projects, layers=False, references=False)
        items = await work_items(two_projects, project_id)
        installations = items["Instalaciones embutidas (sanitarias, eléctricas, gas) piso 2"]["id"]
        await call(
            two_projects,
            "POST",
            f"/projects/{project_id}/sheets/{(await call(two_projects, 'GET', f'/projects/{project_id}/sheets')).json()[0]['id']}/layers",
            WRITER,
            data={"name": "Eléctrica", "discipline": "electrica"},
            files={"file": ("ELE-01.pdf", build_pdf(1), "application/pdf")},
        )
        llm = FakeLlm(
            '{"criteria": ['
            f'{{"workItemId": "{installations}", "text": "Declaración TE1 presentada a la SEC", "discipline": "electrica", "source": "Ficha · memoria eléctrica"}},'
            f'{{"workItemId": "{installations}", "text": "Declaración TE1 presentada a la SEC", "discipline": "electrica", "source": "Ficha · memoria eléctrica"}},'
            '{"workItemId": "NO-EXISTE", "text": "Partida inventada", "discipline": "otra", "source": "ELE-01"}]}'
        )
        monkeypatch.setattr(generate_criteria_proposals_router, "is_tenant_llm_ready", lambda tenant: True)
        monkeypatch.setattr(generate_criteria_proposals_router, "get_llm_client_for_tenant", lambda tenant: llm)

        response = await call(two_projects, "POST", path(project_id), WRITER, json={})

        result = response.json()
        assert (response.status_code, result["created"], result["byModel"], result["usedModel"], result["repeated"]) == (201, 1, 1, True, 1)
        assert result["proposals"][0]["sourceKind"] == "memoria"
        assert result["warnings"] == [
            "La capa «Eléctrica» no es DXF: las reglas solo leen DXF. El modelo puede proponer desde la memoria.",
            "Se descartaron 1 criterios del modelo por partida inexistente, fuera de los pisos o repetidos.",
        ]
        assert "Instalaciones embutidas" in llm.requests[0]

    @pytest.mark.e2e
    async def test_without_assistant_it_warns_and_uses_only_rules(self, two_projects, monkeypatch):
        project_id, _ = await mirador_project(two_projects, references=False)
        monkeypatch.setattr(generate_criteria_proposals_router, "is_tenant_llm_ready", lambda tenant: False)

        response = await call(two_projects, "POST", path(project_id), WRITER, json={"useModel": True})

        assert (response.json()["usedModel"], response.json()["byRules"] > 0) == (False, True)
        assert response.json()["warnings"] == ["El asistente no está configurado en la organización: se propusieron criterios solo con reglas."]

    @pytest.mark.e2e
    async def test_without_specialties_there_is_nothing_to_propose(self, two_projects):
        project_id, _ = await mirador_project(two_projects, layers=False, references=False)

        response = await call(two_projects, "POST", path(project_id), WRITER, json={"useModel": False})
        missing_sheet = await call(two_projects, "POST", path(project_id), WRITER, json={"sheetId": "L-nada"})

        assert (response.status_code, missing_sheet.status_code) == (400, 404)

    @pytest.mark.e2e
    async def test_proposing_and_reviewing_need_plan_write_and_reading_plan_read(self, two_projects):
        project_id, _ = await mirador_project(two_projects, references=False)
        created = (await call(two_projects, "POST", path(project_id), WRITER, json={"useModel": False})).json()
        first = created["proposals"][0]["id"]

        attempts = [
            await call(two_projects, "POST", path(project_id), READER, json={"useModel": False}),
            await call(two_projects, "POST", path(project_id, "/accept"), READER, json={"ids": [first]}),
            await call(two_projects, "POST", path(project_id, "/discard"), READER, json={"ids": [first]}),
            await call(two_projects, "PATCH", path(project_id, f"/{first}"), READER, json={"text": "Otro texto"}),
        ]
        listed = await call(two_projects, "GET", path(project_id), READER)
        no_plan = await call(
            two_projects, "GET", path(project_id), principal_for("auditor").model_copy(update={"permissions": {"dashboard": ["read"]}})
        )
        # Sin ningún permiso en el proyecto, el proyecto no existe para la persona.
        nothing = await call(two_projects, "GET", path(project_id), principal_for("auditor").model_copy(update={"permissions": {}}))

        assert [attempt.status_code for attempt in attempts] == [403, 403, 403, 403]
        assert (listed.status_code, len(listed.json())) == (200, created["created"])
        assert no_plan.status_code == 403
        assert nothing.status_code == 404

    @pytest.mark.e2e
    async def test_an_archived_project_keeps_its_criteria(self, two_projects):
        project_id, _ = await mirador_project(two_projects, references=False)
        first = (await call(two_projects, "POST", path(project_id), WRITER, json={"useModel": False})).json()["proposals"][0]["id"]
        await call(two_projects, "PATCH", f"/projects/{project_id}", APPROVER, json={"status": "archivado"})

        generate = await call(two_projects, "POST", path(project_id), WRITER, json={"useModel": False})
        accept = await call(two_projects, "POST", path(project_id, "/accept"), WRITER, json={"ids": [first]})
        listed = await call(two_projects, "GET", path(project_id))

        assert (generate.status_code, accept.status_code, listed.status_code) == (409, 409, 200)


class TestCriteriaTool:
    @pytest.mark.e2e
    async def test_the_assistant_lists_proposals_with_filters_but_cannot_change_them(self, two_projects):
        project_id, _ = await mirador_project(two_projects, references=False)
        await call(two_projects, "POST", path(project_id), WRITER, json={"useModel": False})
        tool = TOOLS_BY_NAME["list_criteria_proposals"]

        async with two_projects() as session:
            context = ToolContext(session=session, principal=READER, storage=MagicMock(), now=datetime.now(timezone.utc))
            result = await tool.handler(context, parse_tool_input(tool, {"projectId": project_id, "level": 3, "discipline": "estructura"}))

        assert [item["text"] for item in result["criteriaProposals"]] == [
            "Muros M-1 (20 cm), M-2 (20 cm), M-3 (20 cm) y M-4 (25 cm) según EST-01",
            "3 losas L-1 a L-3 de 15 cm según EST-01",
            "Hormigón H30 según EST-01",
            "Acero de refuerzo A630-420H según EST-01",
        ]
        assert (tool.is_write, {name for name in TOOLS_BY_NAME if "criteria" in name}) == (False, {"list_criteria_proposals"})

    @pytest.mark.e2e
    async def test_a_capture_link_accepts_an_accepted_criterion_and_shows_its_origin(self, two_projects):
        project_id, _ = await mirador_project(two_projects, references=False)
        await call(two_projects, "POST", path(project_id), WRITER, json={"useModel": False})
        boards = (await call(two_projects, "GET", path(project_id), params={"level": 2, "discipline": "electrica"})).json()[0]
        await call(two_projects, "POST", path(project_id, "/accept"), WRITER, json={"ids": [boards["id"]]})
        tool = TOOLS_BY_NAME["request_capture_link"]
        auditor = await field_auditor(two_projects)

        async with two_projects() as session:
            context = ToolContext(session=session, principal=auditor, storage=MagicMock(), now=datetime.now(timezone.utc))
            arguments = {"projectId": project_id, "workItemId": boards["workItemId"], "result": "cumple", "criteriaMet": [boards["text"]]}
            link = await tool.handler(context, parse_tool_input(tool, arguments))
            with pytest.raises(Exception, match="no pertenecen a la partida"):
                await tool.handler(context, parse_tool_input(tool, {**arguments, "criteriaMet": ["10 enchufes instalados según ELE-01"]}))
        token = link["captureUrl"].split("#t=")[1]
        described = await call(two_projects, "GET", "/capture", headers={"Authorization": f"capture {token}"})

        assert described.status_code == 200
        assert described.json()["criteriaMet"] == ["8 tableros TD-01 a TD-08 instalados y rotulados según ELE-01"]
        assert described.json()["workItem"]["criteria"] == ["8 tableros TD-01 a TD-08 instalados y rotulados según ELE-01"]
        assert described.json()["workItem"]["criteriaSources"] == {"8 tableros TD-01 a TD-08 instalados y rotulados según ELE-01": "ELE-01 · EL-TABL"}
