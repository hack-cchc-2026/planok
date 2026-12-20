"""Presupuesto y Gantt en PDF: el modelo transcribe, el código arma lo mismo que con el Excel y la persona aplica."""

from pathlib import Path

import pytest
from sqlalchemy import func, select

from src.modules.project.models.budget_chapter_model import BudgetChapter
from src.modules.project.models.budget_item_model import BudgetItem
from src.modules.project_import.routes import get_import_proposal_router
from src.shared.helpers.imports.tests.pdf_support import FakeTranscriber, budget_pdf, gantt_pdf
from test.e2e.project.test_projects_e2e import call
from test.e2e.project_import.test_project_import_e2e import BUDGET_READER, WRITER, XLSX, create_draft

FIXTURES = Path(__file__).resolve().parents[2] / "fixtures" / "imports"
BUDGET_XLSX = (FIXTURES / "presupuesto_mirador_reducido.xlsx").read_bytes()
GANTT_XLSX = (FIXTURES / "gantt_mirador_reducida.xlsx").read_bytes()
BUDGET_PDF = budget_pdf(BUDGET_XLSX)
GANTT_PDF = gantt_pdf(GANTT_XLSX)
PDF = "application/pdf"


async def upload(factory, project_id: str, files: list[tuple[str, bytes, str]]):
    return await call(factory, "POST", f"/projects/{project_id}/imports", WRITER, files=[("files", file) for file in files])


def with_model(monkeypatch, llm) -> None:
    monkeypatch.setattr(get_import_proposal_router, "is_tenant_llm_ready", lambda tenant: llm is not None)
    monkeypatch.setattr(get_import_proposal_router, "get_llm_client_for_tenant", lambda tenant: llm)


def comparable(proposal: dict) -> list[tuple]:
    return [
        (item["id"], item["name"], item["edtCode"], item["chapter"], item["level"], item["plannedDate"], item["weightBp"], item["kind"], item["declaredPct"])
        for item in proposal["workItems"]
    ]


class TestPdfImport:
    @pytest.mark.e2e
    async def test_pdfs_give_the_same_proposal_as_the_excel_and_can_be_applied(self, two_projects, monkeypatch):
        from_excel = await create_draft(two_projects)
        await upload(two_projects, from_excel, [("01_Presupuesto.xlsx", BUDGET_XLSX, XLSX), ("02_Carta_Gantt.xlsx", GANTT_XLSX, XLSX)])
        from_pdf = await create_draft(two_projects)
        uploaded = await upload(two_projects, from_pdf, [("01_Presupuesto.pdf", BUDGET_PDF.data, PDF), ("02_Carta_Gantt.pdf", GANTT_PDF.data, PDF)])
        llm = FakeTranscriber(BUDGET_PDF, GANTT_PDF)
        with_model(monkeypatch, llm)

        excel = (await call(two_projects, "GET", f"/projects/{from_excel}/imports/proposal", BUDGET_READER)).json()
        pdf = (await call(two_projects, "GET", f"/projects/{from_pdf}/imports/proposal", BUDGET_READER)).json()
        calls = len(llm.calls)
        again = (await call(two_projects, "GET", f"/projects/{from_pdf}/imports/proposal", BUDGET_READER)).json()

        assert [item["docType"] for item in uploaded.json()] == ["presupuesto", "gantt"]
        assert comparable(pdf) == comparable(excel)
        assert (pdf["weightSumBp"], pdf["budget"]["directCost"]) == (10_000, excel["budget"]["directCost"])
        assert pdf["project"] == excel["project"]
        first = pdf["workItems"][0]
        assert (first["readByModel"], first["page"], first["source"]) == (True, 1, "02_Carta_Gantt.pdf · página 1 · modelo")
        assert pdf["budget"]["readByModel"] and pdf["budget"]["chapters"][0]["source"] == "01_Presupuesto.pdf · página 1 · modelo"
        assert {"ufValue", "cutoffDate"} <= set(pdf["modelFields"])
        assert (len(llm.calls), again["workItems"]) == (calls, pdf["workItems"])

        applied = await call(
            two_projects, "POST", f"/projects/{from_pdf}/imports/apply", WRITER, json={"project": pdf["project"], "workItems": pdf["workItems"]}
        )
        async with two_projects() as session:
            chapters = await session.scalar(select(func.count()).select_from(BudgetChapter).where(BudgetChapter.project_id == from_pdf))
            items = await session.scalar(select(func.count()).select_from(BudgetItem).where(BudgetItem.project_id == from_pdf))

        assert applied.status_code == 200
        assert (chapters, items) == (len(pdf["budget"]["chapters"]), pdf["budget"]["itemCount"])

    @pytest.mark.e2e
    async def test_without_an_assistant_it_asks_for_the_excel(self, two_projects, monkeypatch):
        project_id = await create_draft(two_projects)
        await upload(two_projects, project_id, [("01_Presupuesto.pdf", BUDGET_PDF.data, PDF), ("02_Carta_Gantt.pdf", GANTT_PDF.data, PDF)])
        with_model(monkeypatch, None)

        proposal = (await call(two_projects, "GET", f"/projects/{project_id}/imports/proposal", WRITER)).json()

        assert proposal["workItems"] == [] and proposal["budget"] is None
        assert [warning["message"] for warning in proposal["warnings"] if warning["origin"] in ("presupuesto", "gantt")] == [
            "El asistente de la organización no está configurado: el presupuesto en PDF no se leyó. Sube el presupuesto en Excel.",
            "El asistente de la organización no está configurado: la Gantt en PDF no se leyó. Sube la Gantt en Excel.",
        ]

    @pytest.mark.e2e
    async def test_a_partial_reading_shows_what_is_missing_as_warnings(self, two_projects, monkeypatch):
        project_id = await create_draft(two_projects)
        await upload(two_projects, project_id, [("01_Presupuesto.pdf", BUDGET_PDF.data, PDF), ("02_Carta_Gantt.pdf", GANTT_PDF.data, PDF)])
        with_model(monkeypatch, FakeTranscriber(BUDGET_PDF, GANTT_PDF, omitted_pages={2}))

        proposal = (await call(two_projects, "GET", f"/projects/{project_id}/imports/proposal", BUDGET_READER)).json()
        budget_warnings = [warning["message"] for warning in proposal["warnings"] if warning["origin"] == "presupuesto"]

        assert proposal["weightSumBp"] == 10_000
        assert any(message.startswith("Los capítulos suman") for message in budget_warnings)
