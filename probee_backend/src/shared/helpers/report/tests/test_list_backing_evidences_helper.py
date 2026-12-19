from datetime import date

import pytest

from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.result_enum import Result
from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.helpers.report.list_backing_evidences_helper import (
    list_backing_evidences,
)
from src.shared.helpers.rules.map_current_evidences_helper import map_current_evidences
from src.shared.helpers.rules.tests.rules_support import (
    build_evidence,
    build_instant,
    build_work_item,
)


class TestListBackingEvidences:
    @pytest.mark.unit
    def test_lists_only_completed_work_items_from_newest_to_oldest_verification(self):
        work_items = [build_work_item(f"P0{number}", 5, date(2026, 12, 10)) for number in range(1, 5)]
        evidences = [
            build_evidence("E1", "P01", reviewed_at=build_instant(10)),
            build_evidence("E2", "P02", reviewed_at=build_instant(14)),
            build_evidence("E3", "P03", EvidenceStatus.PENDING),
            build_evidence("E4", "P04", result=Result.OBSERVED, reviewed_at=build_instant(16)),
        ]
        statuses = {
            "P01": WorkItemStatus.COMPLETED,
            "P02": WorkItemStatus.COMPLETED,
            "P03": WorkItemStatus.IN_REVIEW,
            "P04": WorkItemStatus.OBSERVED,
        }

        backing = list_backing_evidences(work_items, statuses, map_current_evidences(evidences))

        assert [item.work_item_id for item in backing] == ["P02", "P01"]

    @pytest.mark.unit
    def test_carries_the_photo_the_reviewer_and_the_verification_instant(self):
        work_item = build_work_item("P01")
        evidence = build_evidence("E1", "P01", reviewed_at=build_instant(10)).model_copy(
            update={"reviewed_by": "Dani"}
        )

        backing = list_backing_evidences(
            [work_item], {"P01": WorkItemStatus.COMPLETED}, map_current_evidences([evidence])
        )

        item = backing[0]
        assert (item.evidence_id, item.photo_url, item.reviewed_by, item.verified_at) == (
            "E1",
            "/photo.jpg",
            "Dani",
            build_instant(10),
        )

    @pytest.mark.unit
    def test_breaks_ties_by_work_item_id_descending(self):
        work_items = [build_work_item("P01"), build_work_item("P02")]
        evidences = [
            build_evidence("E1", "P01", reviewed_at=build_instant(10)),
            build_evidence("E2", "P02", reviewed_at=build_instant(10)),
        ]
        statuses = {"P01": WorkItemStatus.COMPLETED, "P02": WorkItemStatus.COMPLETED}

        backing = list_backing_evidences(work_items, statuses, map_current_evidences(evidences))

        assert [item.work_item_id for item in backing] == ["P02", "P01"]
