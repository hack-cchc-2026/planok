from datetime import date

import pytest

from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.helpers.rules.list_late_work_items_helper import list_late_work_items
from src.shared.helpers.rules.tests.rules_support import TODAY, build_work_item


class TestListLateWorkItems:
    @pytest.mark.unit
    def test_lists_only_late_items_ordered_by_days_late(self):
        work_items = [
            build_work_item("P01", 5, date(2026, 12, 17)),
            build_work_item("P02", 5, date(2026, 12, 12)),
            build_work_item("P03", 5, date(2026, 12, 10)),
        ]
        statuses = {
            "P01": WorkItemStatus.LATE,
            "P02": WorkItemStatus.LATE,
            "P03": WorkItemStatus.IN_REVIEW,
        }

        late_work_items = list_late_work_items(work_items, statuses, TODAY)

        result = [(item.work_item_id, item.days_late) for item in late_work_items]

        assert result == [("P02", 6), ("P01", 1)]
