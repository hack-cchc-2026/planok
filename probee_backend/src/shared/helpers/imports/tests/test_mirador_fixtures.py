"""Lectores con versiones reducidas de los Excel del Edificio Mirador Los Aromos (test/fixtures/imports)."""

from datetime import date
from pathlib import Path

import pytest

from src.shared.enums.work_item_kind_enum import WorkItemKind
from src.shared.helpers.imports.build_import_proposal_helper import build_import_proposal
from src.shared.helpers.imports.read_budget_workbook_helper import read_budget_workbook
from src.shared.helpers.imports.read_gantt_workbook_helper import read_gantt_workbook

FIXTURES = Path(__file__).resolve().parents[5] / "test" / "fixtures" / "imports"
BUDGET = (FIXTURES / "presupuesto_mirador_reducido.xlsx").read_bytes()
GANTT = (FIXTURES / "gantt_mirador_reducida.xlsx").read_bytes()


@pytest.mark.unit
class TestMiradorWorkbooks:
    def test_reads_the_itemized_sheet_and_not_the_summary(self):
        budget = read_budget_workbook(BUDGET, "01_Presupuesto.xlsx")

        assert budget.sheet_name == "Presupuesto"
        assert [chapter.name for chapter in budget.chapters] == [
            "OBRAS PROVISORIAS E INSTALACIÓN DE FAENAS",
            "MOVIMIENTO DE TIERRAS Y SOCALZADOS",
            "OBRA GRUESA",
        ]
        assert budget.items[0].code == "1.1"
        assert (budget.items[0].unit, budget.items[0].quantity, budget.items[0].unit_price, budget.items[0].total) == ("gl", 1, 4200, 4200)
        assert budget.warnings == []

    def test_reads_the_uf_value_and_the_percentages_from_the_parameters_sheet(self):
        parameters = read_budget_workbook(BUDGET, "01_Presupuesto.xlsx").parameters

        assert (parameters.currency, parameters.uf_value) == ("UF", 41000)
        assert (parameters.overhead_pct, parameters.profit_pct, parameters.vat_pct) == (13, 7, 19)

    def test_reads_the_programa_sheet_with_its_cutoff_date_and_floors(self):
        gantt = read_gantt_workbook(GANTT, "02_Carta_Gantt.xlsx")
        by_edt = {activity.edt_code: activity for activity in gantt.activities}

        assert gantt.cutoff_date == date(2027, 12, 15)
        assert gantt.warnings == []
        assert (by_edt["3.11"].name, by_edt["3.11"].level) == ("Obra gruesa piso 1 (muros + losa)", 1)
        assert by_edt["3.3"].level == -2
        assert (by_edt["2.1"].planned_pct, by_edt["2.1"].actual_pct) == (100, 98)

    def test_the_proposal_sums_10000_and_leaves_milestones_and_reception_as_control(self):
        proposal = build_import_proposal(
            None,
            read_budget_workbook(BUDGET, "01_Presupuesto.xlsx"),
            read_gantt_workbook(GANTT, "02_Carta_Gantt.xlsx"),
        )
        control = [item.edt_code for item in proposal.work_items if item.kind == WorkItemKind.CONTROL]

        assert sum(item.weight_bp for item in proposal.work_items) == 10_000
        assert control == ["0", "9.1", "9.2", "9.3", "9.4"]
        assert proposal.project.cutoff_date == date(2027, 12, 15)
