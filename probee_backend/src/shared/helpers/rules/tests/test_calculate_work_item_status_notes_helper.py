import pytest

from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.result_enum import Result
from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.enums.work_item_status_note_enum import WorkItemStatusNote
from src.shared.helpers.rules.calculate_work_item_status_notes_helper import (
    calculate_work_item_status_notes,
)
from src.shared.helpers.rules.tests.rules_support import build_evidence


class TestCalculateWorkItemStatusNotes:
    @pytest.mark.unit
    def test_late_with_a_pending_evidence_is_in_review(self):
        pending = build_evidence(status=EvidenceStatus.PENDING)

        notes = calculate_work_item_status_notes(WorkItemStatus.LATE, [pending])

        assert notes == [WorkItemStatusNote.IN_REVIEW]

    @pytest.mark.unit
    def test_late_with_an_observed_current_evidence_is_observed(self):
        observed = build_evidence(result=Result.OBSERVED)

        notes = calculate_work_item_status_notes(WorkItemStatus.LATE, [observed])

        assert notes == [WorkItemStatusNote.OBSERVED]

    @pytest.mark.unit
    def test_late_with_observed_and_pending_lists_both(self):
        observed = build_evidence("E1", result=Result.OBSERVED)
        pending = build_evidence("E2", status=EvidenceStatus.PENDING)

        notes = calculate_work_item_status_notes(WorkItemStatus.LATE, [observed, pending])

        assert notes == [WorkItemStatusNote.OBSERVED, WorkItemStatusNote.IN_REVIEW]

    @pytest.mark.unit
    def test_a_note_that_repeats_the_status_is_left_out(self):
        observed = build_evidence("E1", result=Result.OBSERVED)
        pending = build_evidence("E2", status=EvidenceStatus.PENDING)

        observed_notes = calculate_work_item_status_notes(
            WorkItemStatus.OBSERVED, [observed, pending]
        )
        in_review_notes = calculate_work_item_status_notes(WorkItemStatus.IN_REVIEW, [pending])

        assert (observed_notes, in_review_notes) == ([WorkItemStatusNote.IN_REVIEW], [])

    @pytest.mark.unit
    def test_completed_has_no_notes(self):
        verified = build_evidence("E1")
        pending = build_evidence("E2", status=EvidenceStatus.PENDING)

        notes = calculate_work_item_status_notes(WorkItemStatus.COMPLETED, [verified, pending])

        assert notes == []

    @pytest.mark.unit
    def test_a_pending_evidence_with_an_observed_result_is_only_in_review(self):
        pending_observed = build_evidence(status=EvidenceStatus.PENDING, result=Result.OBSERVED)

        notes = calculate_work_item_status_notes(WorkItemStatus.LATE, [pending_observed])

        assert notes == [WorkItemStatusNote.IN_REVIEW]

    @pytest.mark.unit
    def test_rejected_evidence_adds_no_note(self):
        rejected = build_evidence(status=EvidenceStatus.REJECTED)

        notes = calculate_work_item_status_notes(WorkItemStatus.LATE, [rejected])

        assert notes == []
