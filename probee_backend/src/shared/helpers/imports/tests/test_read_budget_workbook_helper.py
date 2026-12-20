import pytest

from src.shared.helpers.imports.read_budget_workbook_helper import read_budget_workbook
from src.shared.helpers.imports.tests.workbook_support import build_budget_workbook, build_unrelated_workbook


@pytest.mark.unit
class TestReadBudgetWorkbook:
    def test_reads_chapters_items_and_direct_cost(self):
        budget = read_budget_workbook(build_budget_workbook(), "presupuesto.xlsx")

        assert budget is not None
        assert budget.sheet_name == "Presupuesto"
        assert [(chapter.code, chapter.name, chapter.direct_cost) for chapter in budget.chapters] == [
            ("1", "OBRAS PRELIMINARES", 300),
            ("2", "OBRA GRUESA", 1200),
            ("3", "TERMINACIONES", 500),
        ]
        # 2.1 agrupa 2.1.1 y 2.1.2: no se cuenta dos veces.
        assert [item.code for item in budget.items] == ["1.1", "1.2", "2.1.1", "2.1.2", "2.2", "3.1"]
        assert budget.direct_cost == 2000
        assert budget.warnings == []

    def test_keeps_the_source_cell_of_each_item(self):
        budget = read_budget_workbook(build_budget_workbook(), "presupuesto.xlsx")

        assert budget.items[0].source == "presupuesto.xlsx · hoja Presupuesto · fila 6"
        assert (budget.items[0].unit, budget.items[0].quantity, budget.items[0].unit_price) == ("gl", 1, 200)

    def test_reads_uf_overhead_profit_and_vat(self):
        parameters = read_budget_workbook(build_budget_workbook(), "presupuesto.xlsx").parameters

        assert (parameters.currency, parameters.uf_value) == ("UF", 39500.25)
        assert (parameters.overhead_pct, parameters.profit_pct, parameters.vat_pct) == (13, 7, 19)

    def test_reads_the_percentages_from_the_footer_without_a_parameters_sheet(self):
        parameters = read_budget_workbook(build_budget_workbook(with_parameters=False), "presupuesto.xlsx").parameters

        assert (parameters.overhead_pct, parameters.profit_pct, parameters.vat_pct) == (13, 7, 19)
        assert parameters.uf_value is None

    def test_warns_and_continues_when_quantity_times_price_does_not_match(self):
        budget = read_budget_workbook(build_budget_workbook(mismatched_item=True), "presupuesto.xlsx")

        assert any("Ítem 2.1.1" in warning and "cantidad × P.U. da 600,00" in warning for warning in budget.warnings)
        assert any("capítulo dice" in warning for warning in budget.warnings)
        assert any("costo directo del presupuesto" in warning for warning in budget.warnings)
        assert budget.chapters[1].direct_cost == 1250

    def test_a_workbook_without_budget_headers_is_not_a_budget(self):
        assert read_budget_workbook(build_unrelated_workbook(), "contactos.xlsx") is None
