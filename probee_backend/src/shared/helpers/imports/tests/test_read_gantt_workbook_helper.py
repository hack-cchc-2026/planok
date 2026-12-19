from datetime import date

import pytest

from src.shared.helpers.imports.read_gantt_workbook_helper import read_gantt_workbook
from src.shared.helpers.imports.tests.workbook_support import CUTOFF, build_gantt_workbook, build_unrelated_workbook


@pytest.mark.unit
class TestReadGanttWorkbook:
    def test_reads_the_programa_sheet_and_marks_summary_rows(self):
        gantt = read_gantt_workbook(build_gantt_workbook(), "gantt.xlsx")

        assert gantt is not None
        assert gantt.sheet_name == "Programa"
        assert [activity.edt_code for activity in gantt.activities if activity.is_summary] == ["1", "2", "3", "4"]
        assert len(gantt.activities) == 13

    def test_reads_dates_durations_progress_chapter_and_floor(self):
        gantt = read_gantt_workbook(build_gantt_workbook(), "gantt.xlsx")
        by_edt = {activity.edt_code: activity for activity in gantt.activities}

        partition = by_edt["3.2"]
        assert (partition.name, partition.chapter_code, partition.level) == ("Tabiquería piso 2", "3", 2)
        assert (partition.start, partition.end, partition.duration_days) == (date(2027, 11, 11), date(2027, 12, 31), 30)
        assert (partition.planned_pct, partition.actual_pct, partition.predecessors) == (30, 0, "9")
        assert by_edt["2.1"].level == -1
        assert by_edt["1.1"].level is None
        assert by_edt["1.1"].source == "gantt.xlsx · hoja Programa · fila 6"

    def test_proposes_the_cutoff_date(self):
        assert read_gantt_workbook(build_gantt_workbook(), "gantt.xlsx").cutoff_date == CUTOFF

    def test_warns_when_the_cutoff_date_is_missing(self):
        gantt = read_gantt_workbook(build_gantt_workbook(with_cutoff=False), "gantt.xlsx")

        assert gantt.cutoff_date is None
        assert any("fecha de corte" in warning for warning in gantt.warnings)

    def test_a_workbook_without_schedule_headers_is_not_a_gantt(self):
        assert read_gantt_workbook(build_unrelated_workbook(), "contactos.xlsx") is None
