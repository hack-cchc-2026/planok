from datetime import date

import pytest

from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.helpers.rules.calculate_deviation_days_helper import (
    calculate_deviation_days,
)
from src.shared.helpers.rules.tests.rules_support import (
    TODAY,
    build_evidence,
    build_instant,
    build_work_item,
)


class TestCalculateDeviationDays:
    @pytest.mark.unit
    def test_weighted_average_of_late_and_verified_deviations(self):
        work_items = [
            build_work_item("P01", 10, date(2026, 12, 10)),
            build_work_item("P02", 30, date(2026, 12, 15)),
        ]
        statuses = {"P01": WorkItemStatus.COMPLETED, "P02": WorkItemStatus.LATE}
        current_evidences = {"P01": build_evidence(reviewed_at=build_instant(12))}

        deviation = calculate_deviation_days(work_items, statuses, current_evidences, TODAY)

        assert deviation == (10 * 2 + 30 * 3) / 40

    @pytest.mark.unit
    def test_ignores_items_planned_after_today(self):
        work_items = [build_work_item("P01", 10, date(2026, 12, 19))]
        statuses = {"P01": WorkItemStatus.PENDING}

        deviation = calculate_deviation_days(work_items, statuses, {}, TODAY)

        assert deviation == 0.0

    @pytest.mark.unit
    def test_verification_before_the_planned_date_is_negative(self):
        work_items = [build_work_item("P01", 10, date(2026, 12, 10))]
        statuses = {"P01": WorkItemStatus.COMPLETED}
        current_evidences = {"P01": build_evidence(reviewed_at=build_instant(8))}

        deviation = calculate_deviation_days(work_items, statuses, current_evidences, TODAY)

        assert deviation == -2
