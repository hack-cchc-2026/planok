from datetime import date

import pytest

from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.enums.zone_tone_enum import ZoneTone
from src.shared.helpers.report.calculate_zone_progress_helper import (
    calculate_zone_progress,
)
from src.shared.helpers.report.tests.report_support import (
    build_zone,
    build_zone_work_item,
)

TODAY = date(2026, 12, 18)


class TestCalculateZoneProgress:
    @pytest.mark.unit
    def test_computes_plan_actual_late_count_and_tone_per_zone(self):
        zones = [build_zone("z-1"), build_zone("z-2"), build_zone("z-3")]
        work_items = [
            build_zone_work_item("P01", "z-1", 6, date(2026, 12, 10)),
            build_zone_work_item("P02", "z-1", 4, date(2026, 12, 20)),
            build_zone_work_item("P03", "z-2", 5, date(2026, 12, 10)),
            build_zone_work_item("P04", "z-2", 5, date(2026, 12, 18)),
        ]
        statuses = {
            "P01": WorkItemStatus.COMPLETED,
            "P02": WorkItemStatus.PENDING,
            "P03": WorkItemStatus.LATE,
            "P04": WorkItemStatus.PENDING,
        }

        progress = calculate_zone_progress(zones, work_items, statuses, TODAY)

        result = [(zone.zone_id, zone.planned_pct, zone.actual_pct, zone.late_count, zone.tone) for zone in progress]
        assert result == [
            ("z-1", 60, 60, 0, ZoneTone.GREEN),
            ("z-2", 100, 0, 1, ZoneTone.RED),
            ("z-3", 0, 0, 0, ZoneTone.GRAY),
        ]
