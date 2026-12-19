from datetime import date

import pytest

from src.shared.enums.work_item_kind_enum import WorkItemKind
from src.shared.helpers.imports.build_import_proposal_helper import build_import_proposal
from src.shared.helpers.imports.read_budget_workbook_helper import read_budget_workbook
from src.shared.helpers.imports.read_gantt_workbook_helper import read_gantt_workbook
from src.shared.helpers.imports.tests.workbook_support import build_budget_workbook, build_gantt_workbook
from src.shared.schemas.project_sheet_schema import ProjectSheetSchema

SHEET = ProjectSheetSchema(
    name="Edificio Mirador Los Aromos",
    address="Los Aromos 123, Ñuñoa",
    owner_name="Inmobiliaria Los Aromos SpA",
    contractor_name="Constructora Mirador Ltda.",
    contract_mode="Suma alzada",
    retention_pct=5,
)


def build(sheet=SHEET, with_budget=True):
    budget = read_budget_workbook(build_budget_workbook(), "presupuesto.xlsx") if with_budget else None
    gantt = read_gantt_workbook(build_gantt_workbook(), "gantt.xlsx")
    return build_import_proposal(sheet, budget, gantt, "ficha.pdf")


@pytest.mark.unit
class TestBuildImportProposal:
    def test_proposes_one_work_item_per_activity_with_weights_that_sum_10000(self):
        proposal = build()

        assert [item.edt_code for item in proposal.work_items] == ["1.1", "1.2", "2.1", "2.2", "2.3", "3.1", "3.2", "4.1", "5"]
        assert [item.weight_bp for item in proposal.work_items] == [750, 750, 2000, 2000, 2000, 625, 1875, 0, 0]
        assert sum(item.weight_bp for item in proposal.work_items) == 10_000
        assert [item.id for item in proposal.work_items][:2] == ["P001", "P002"]

    def test_milestones_and_activities_outside_the_budget_are_control(self):
        by_edt = {item.edt_code: item for item in build().work_items}

        assert by_edt["4.1"].kind == WorkItemKind.CONTROL
        assert by_edt["5"].kind == WorkItemKind.CONTROL
        assert by_edt["3.2"].kind == WorkItemKind.PAYMENT

    def test_keeps_chapter_floor_dates_progress_and_source(self):
        item = next(item for item in build().work_items if item.edt_code == "3.2")

        assert (item.chapter, item.level, item.planned_start, item.planned_date) == (
            "TERMINACIONES", 2, date(2027, 11, 11), date(2027, 12, 31)
        )
        assert (item.declared_pct, item.planned_pct) == (0, 30)
        assert item.source == "gantt.xlsx · hoja Programa · fila 14"

    def test_merges_the_data_sheet_budget_parameters_and_cutoff_date_with_their_sources(self):
        proposal = build()

        assert proposal.project.name == "Edificio Mirador Los Aromos"
        assert (proposal.project.overhead_pct, proposal.project.uf_value) == (13, 39500.25)
        assert proposal.project.cutoff_date == date(2027, 12, 15)
        assert (proposal.project.start_date, proposal.project.end_date) == (date(2027, 1, 4), date(2027, 12, 31))
        assert proposal.sources["ownerName"] == "ficha.pdf"
        assert proposal.sources["cutoffDate"] == "gantt.xlsx · hoja Programa"
        assert proposal.sources["overheadPct"].startswith("presupuesto.xlsx · hoja Parámetros")

    def test_warns_about_the_chapter_that_is_not_in_the_budget(self):
        messages = [warning.message for warning in build().warnings]

        assert any("capítulo 5" in message and "control" in message for message in messages)

    def test_summarizes_the_budget_by_chapter(self):
        budget = build().budget

        assert budget.direct_cost == 2000
        assert [(chapter.code, chapter.payment_item_count) for chapter in budget.chapters] == [("1", 2), ("2", 3), ("3", 2)]

    def test_without_a_budget_weights_follow_the_durations(self):
        proposal = build(sheet=None, with_budget=False)

        assert sum(item.weight_bp for item in proposal.work_items) == 10_000
        assert any("Falta el presupuesto" in warning.message for warning in proposal.warnings)
        assert proposal.project.name is None
