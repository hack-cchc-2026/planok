import pytest

from src.shared.enums.flag_enum import Flag
from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.enums.work_item_status_note_enum import WorkItemStatusNote
from src.shared.helpers.rules.calculate_actual_progress_helper import (
    calculate_actual_progress,
)
from src.shared.helpers.rules.calculate_deviation_days_helper import (
    calculate_deviation_days,
)
from src.shared.helpers.rules.calculate_planned_progress_helper import (
    calculate_planned_progress,
)
from src.shared.helpers.rules.calculate_work_item_statuses_helper import (
    calculate_work_item_statuses,
)
from src.shared.helpers.rules.list_late_work_items_helper import list_late_work_items
from src.shared.helpers.rules.map_current_evidences_helper import map_current_evidences
from src.shared.helpers.rules.map_work_item_status_notes_helper import (
    map_work_item_status_notes,
)
from src.shared.helpers.seed.load_seed_data_helper import load_seed_data


def find_ids_with_status(
    statuses: dict[str, WorkItemStatus],
    status: WorkItemStatus,
) -> list[str]:
    return sorted(
        work_item_id for work_item_id, value in statuses.items() if value == status
    )


class TestSeedScenarios:
    @pytest.mark.unit
    def test_t1_dashboard_with_seed_data(self):
        seed = load_seed_data()
        today = seed.project.simulated_today

        statuses = calculate_work_item_statuses(seed.work_items, seed.evidences, today)
        current_evidences = map_current_evidences(seed.evidences)

        planned = calculate_planned_progress(seed.work_items, today)
        actual = calculate_actual_progress(seed.work_items, statuses)
        deviation_days = calculate_deviation_days(
            seed.work_items, statuses, current_evidences, today
        )

        assert (planned, actual, actual - planned) == (5900, 2700, -3200)
        assert round(deviation_days, 1) == 1.2
        assert deviation_days == 70 / 59

    @pytest.mark.unit
    def test_t2_statuses_with_seed_data(self):
        seed = load_seed_data()
        today = seed.project.simulated_today

        statuses = calculate_work_item_statuses(seed.work_items, seed.evidences, today)

        assert find_ids_with_status(statuses, WorkItemStatus.COMPLETED) == ["P01", "P05", "P13"]
        assert find_ids_with_status(statuses, WorkItemStatus.IN_REVIEW) == ["P07", "P08", "P09"]
        assert find_ids_with_status(statuses, WorkItemStatus.LATE) == ["P03", "P04", "P06", "P11"]
        assert find_ids_with_status(statuses, WorkItemStatus.PENDING) == ["P02", "P10", "P12", "P14", "P15"]
        assert find_ids_with_status(statuses, WorkItemStatus.OBSERVED) == []

    @pytest.mark.unit
    def test_t2_status_notes_with_seed_data(self):
        seed = load_seed_data()
        today = seed.project.simulated_today

        statuses = calculate_work_item_statuses(seed.work_items, seed.evidences, today)
        status_notes = map_work_item_status_notes(seed.work_items, seed.evidences, statuses)

        assert status_notes == {"P03": [WorkItemStatusNote.IN_REVIEW]}

    @pytest.mark.unit
    def test_t3_flags_with_seed_data(self):
        seed = load_seed_data()

        flags_by_evidence = {evidence.id: evidence.flags for evidence in seed.evidences}

        assert flags_by_evidence == {
            "E1": [],
            "E2": [],
            "E3": [],
            "E4": [],
            "E5": [Flag.OUT_OF_ZONE],
            "E6": [Flag.REPEATED_PHOTO],
            "E7": [Flag.STALE_PHOTO],
        }

    @pytest.mark.unit
    def test_late_items_with_seed_data_include_the_overdue_one_in_review(self):
        seed = load_seed_data()
        today = seed.project.simulated_today

        statuses = calculate_work_item_statuses(seed.work_items, seed.evidences, today)
        late_work_items = list_late_work_items(seed.work_items, statuses, today)

        assert [(item.work_item_id, item.days_late) for item in late_work_items] == [
            ("P03", 3),
            ("P04", 2),
            ("P06", 1),
            ("P11", 1),
        ]
