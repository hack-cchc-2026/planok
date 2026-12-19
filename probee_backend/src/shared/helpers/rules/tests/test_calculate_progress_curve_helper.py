from datetime import date

import pytest

from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.helpers.rules.calculate_progress_curve_helper import (
    calculate_progress_curve,
)
from src.shared.helpers.rules.tests.rules_support import (
    TODAY,
    build_evidence,
    build_instant,
    build_work_item,
)


class TestCalculateProgressCurve:
    @pytest.mark.unit
    def test_planned_and_actual_are_cumulative_by_day(self):
        work_items = [
            build_work_item("P01", 1000, date(2026, 12, 10)),
            build_work_item("P02", 2000, date(2026, 12, 20)),
        ]
        statuses = {"P01": WorkItemStatus.COMPLETED, "P02": WorkItemStatus.PENDING}
        current_evidences = {"P01": build_evidence(reviewed_at=build_instant(12))}

        curve = calculate_progress_curve(work_items, statuses, current_evidences, TODAY)

        points = [(point.day.day, point.planned, point.actual) for point in curve]

        assert points == [(10, 10.0, 0.0), (12, 10.0, 10.0), (18, 10.0, 10.0), (20, 30.0, 10.0)]

    @pytest.mark.unit
    def test_points_are_percentages_with_two_decimals(self):
        work_items = [
            build_work_item("P01", 3333, date(2026, 12, 10)),
            build_work_item("P02", 6667, date(2026, 12, 20)),
        ]
        statuses = {"P01": WorkItemStatus.COMPLETED, "P02": WorkItemStatus.PENDING}
        current_evidences = {"P01": build_evidence(reviewed_at=build_instant(12))}

        curve = calculate_progress_curve(work_items, statuses, current_evidences, TODAY)

        assert [(point.planned, point.actual) for point in curve][-1] == (100.0, 33.33)
