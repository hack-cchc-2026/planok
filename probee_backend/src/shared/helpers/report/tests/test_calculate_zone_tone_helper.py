import pytest

from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.enums.zone_tone_enum import ZoneTone
from src.shared.helpers.report.calculate_zone_tone_helper import calculate_zone_tone


class TestCalculateZoneTone:
    @pytest.mark.unit
    @pytest.mark.parametrize(
        ("statuses", "expected"),
        [
            ([WorkItemStatus.COMPLETED, WorkItemStatus.OBSERVED, WorkItemStatus.LATE], ZoneTone.RED),
            ([WorkItemStatus.COMPLETED, WorkItemStatus.OBSERVED], ZoneTone.YELLOW),
            ([WorkItemStatus.PENDING, WorkItemStatus.IN_REVIEW], ZoneTone.YELLOW),
            ([WorkItemStatus.COMPLETED, WorkItemStatus.PENDING], ZoneTone.GREEN),
            ([WorkItemStatus.PENDING], ZoneTone.GRAY),
            ([], ZoneTone.GRAY),
        ],
    )
    def test_follows_the_traffic_light_priority(self, statuses, expected):
        assert calculate_zone_tone(statuses) == expected
