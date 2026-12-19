from datetime import date

import pytest

from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.helpers.rules.calculate_actual_progress_helper import (
    calculate_actual_progress,
)
from src.shared.helpers.rules.calculate_planned_progress_helper import (
    calculate_planned_progress,
)
from src.shared.helpers.rules.tests.rules_support import build_work_item


class TestProgressHelpers:
    @pytest.mark.unit
    def test_planned_progress_sums_the_basis_points_planned_on_or_before_the_date(self):
        work_items = [
            build_work_item("P01", 1000, date(2026, 12, 10)),
            build_work_item("P02", 2000, date(2026, 12, 18)),
            build_work_item("P03", 3000, date(2026, 12, 19)),
        ]

        progress = calculate_planned_progress(work_items, date(2026, 12, 18))

        assert progress == 3000

    @pytest.mark.unit
    def test_actual_progress_sums_the_basis_points_of_completed_items(self):
        work_items = [
            build_work_item("P01", 1000),
            build_work_item("P02", 2000),
            build_work_item("P03", 3000),
        ]
        statuses = {
            "P01": WorkItemStatus.COMPLETED,
            "P02": WorkItemStatus.OBSERVED,
            "P03": WorkItemStatus.COMPLETED,
        }

        progress = calculate_actual_progress(work_items, statuses)

        assert progress == 4000
