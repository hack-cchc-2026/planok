import pytest

from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.helpers.report.count_work_items_by_status_helper import (
    count_work_items_by_status,
)


class TestCountWorkItemsByStatus:
    @pytest.mark.unit
    def test_counts_every_status_including_the_empty_ones(self):
        statuses = {
            "P01": WorkItemStatus.COMPLETED,
            "P02": WorkItemStatus.COMPLETED,
            "P03": WorkItemStatus.LATE,
        }

        counts = count_work_items_by_status(statuses)

        assert counts == {
            WorkItemStatus.COMPLETED: 2,
            WorkItemStatus.OBSERVED: 0,
            WorkItemStatus.IN_REVIEW: 0,
            WorkItemStatus.LATE: 1,
            WorkItemStatus.PENDING: 0,
        }
