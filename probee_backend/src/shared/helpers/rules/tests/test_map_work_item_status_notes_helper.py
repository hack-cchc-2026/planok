import pytest

from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.enums.work_item_status_note_enum import WorkItemStatusNote
from src.shared.helpers.rules.map_work_item_status_notes_helper import (
    map_work_item_status_notes,
)
from src.shared.helpers.rules.tests.rules_support import build_evidence, build_work_item


class TestMapWorkItemStatusNotes:
    @pytest.mark.unit
    def test_only_work_items_with_notes_are_listed(self):
        work_items = [build_work_item("P01"), build_work_item("P02")]
        evidences = [build_evidence("E1", work_item_id="P01", status=EvidenceStatus.PENDING)]
        statuses = {"P01": WorkItemStatus.LATE, "P02": WorkItemStatus.LATE}

        status_notes = map_work_item_status_notes(work_items, evidences, statuses)

        assert status_notes == {"P01": [WorkItemStatusNote.IN_REVIEW]}
