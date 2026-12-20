"""Criterios de calidad con el modelo para las partidas sin criterios, sin necesitar planos."""

import pytest

from src.modules.criteria.routes import generate_quality_criteria_router
from test.e2e.project.test_projects_e2e import call, plan_manager
from test.e2e.project_import.test_arrange_plan_e2e import FakeLlm, draft_with_work_items, read_work_items

WRITER = plan_manager("write")
READER = plan_manager()


class TestGenerateQualityCriteria:
    @pytest.mark.e2e
    async def test_writes_criteria_marked_as_ai_only_for_work_items_without_criteria(self, two_projects, monkeypatch):
        project_id = await draft_with_work_items(two_projects, with_plan=False)
        llm = FakeLlm(
            ['{"criteria": [{"workItemId": "A1", "texts": ["Hojas alineadas", "Cierre firme"]}, {"workItemId": "A2", "texts": ["Fijas al cielo"]}]}', '{"criteria": []}']
        )
        monkeypatch.setattr(generate_quality_criteria_router, "is_tenant_llm_ready", lambda tenant: True)
        monkeypatch.setattr(generate_quality_criteria_router, "get_llm_client_for_tenant", lambda tenant: llm)

        first = await call(two_projects, "POST", f"/projects/{project_id}/quality-criteria", WRITER)
        second = await call(two_projects, "POST", f"/projects/{project_id}/quality-criteria", WRITER)
        items = await read_work_items(two_projects, project_id)

        assert (first.status_code, first.json()["workItemsWithNewCriteria"], first.json()["usedModel"]) == (200, 2, True)
        assert items["A1"]["criteria"] == ["Hojas alineadas", "Cierre firme"]
        assert items["A1"]["criteriaSources"]["Cierre firme"] == "Sugerido por IA"
        # La segunda vez solo se le piden las que siguen sin criterios: no se pisan las que ya tienen.
        assert (second.status_code, second.json()["workItemsWithNewCriteria"]) == (200, 0)
        assert "Puertas de acceso principal" not in llm.requests[1]
        assert "Pantalla de proyección" in llm.requests[1]

    @pytest.mark.e2e
    async def test_without_assistant_it_warns_and_changes_nothing(self, two_projects, monkeypatch):
        project_id = await draft_with_work_items(two_projects, with_plan=False)
        monkeypatch.setattr(generate_quality_criteria_router, "is_tenant_llm_ready", lambda tenant: False)

        response = await call(two_projects, "POST", f"/projects/{project_id}/quality-criteria", WRITER)
        items = await read_work_items(two_projects, project_id)

        assert (response.json()["workItemsWithNewCriteria"], response.json()["usedModel"]) == (0, False)
        assert "asistente no está configurado" in response.json()["warnings"][0]
        assert items["A1"]["criteria"] == []

    @pytest.mark.e2e
    async def test_requires_plan_write(self, two_projects):
        project_id = await draft_with_work_items(two_projects, with_plan=False)

        response = await call(two_projects, "POST", f"/projects/{project_id}/quality-criteria", READER)

        assert response.status_code == 403
