from datetime import date

import pytest

from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.result_enum import Result
from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.helpers.rules.calculate_work_item_status_helper import (
    calculate_work_item_status,
)
from src.shared.helpers.rules.tests.rules_support import (
    TODAY,
    build_evidence,
    build_work_item,
)


class TestCalculateWorkItemStatus:
    @pytest.mark.unit
    def test_verified_complies_is_completed(self):
        evidence = build_evidence(result=Result.COMPLIES)

        status = calculate_work_item_status(build_work_item(), [evidence], TODAY)

        assert status == WorkItemStatus.COMPLETED

    @pytest.mark.unit
    def test_verified_observed_is_observed_while_on_time(self):
        evidence = build_evidence(result=Result.OBSERVED)
        work_item = build_work_item(planned_date=TODAY)

        status = calculate_work_item_status(work_item, [evidence], TODAY)

        assert status == WorkItemStatus.OBSERVED

    @pytest.mark.unit
    def test_verified_observed_is_late_when_overdue(self):
        evidence = build_evidence(result=Result.OBSERVED)

        status = calculate_work_item_status(build_work_item(), [evidence], TODAY)

        assert status == WorkItemStatus.LATE

    @pytest.mark.unit
    def test_pending_evidence_is_in_review_while_on_time(self):
        evidence = build_evidence(status=EvidenceStatus.PENDING)
        work_item = build_work_item(planned_date=TODAY)

        status = calculate_work_item_status(work_item, [evidence], TODAY)

        assert status == WorkItemStatus.IN_REVIEW

    @pytest.mark.unit
    def test_pending_evidence_is_late_when_overdue(self):
        evidence = build_evidence(status=EvidenceStatus.PENDING)

        status = calculate_work_item_status(build_work_item(), [evidence], TODAY)

        assert status == WorkItemStatus.LATE

    @pytest.mark.unit
    def test_observed_wins_over_a_newer_pending_evidence_while_on_time(self):
        observed = build_evidence("E1", result=Result.OBSERVED)
        pending = build_evidence("E2", status=EvidenceStatus.PENDING)
        work_item = build_work_item(planned_date=TODAY)

        status = calculate_work_item_status(work_item, [observed, pending], TODAY)

        assert status == WorkItemStatus.OBSERVED

    @pytest.mark.unit
    def test_completed_wins_over_lateness(self):
        evidence = build_evidence(result=Result.COMPLIES)
        work_item = build_work_item(planned_date=date(2026, 12, 1))

        status = calculate_work_item_status(work_item, [evidence], TODAY)

        assert status == WorkItemStatus.COMPLETED

    @pytest.mark.unit
    def test_completed_wins_over_a_newer_pending_evidence(self):
        verified = build_evidence("E1")
        pending = build_evidence("E2", status=EvidenceStatus.PENDING)

        status = calculate_work_item_status(build_work_item(), [verified, pending], TODAY)

        assert status == WorkItemStatus.COMPLETED

    @pytest.mark.unit
    def test_overdue_without_evidence_is_late(self):
        work_item = build_work_item(planned_date=date(2026, 12, 17))

        status = calculate_work_item_status(work_item, [], TODAY)

        assert status == WorkItemStatus.LATE

    @pytest.mark.unit
    def test_planned_date_today_is_pending(self):
        work_item = build_work_item(planned_date=TODAY)

        status = calculate_work_item_status(work_item, [], TODAY)

        assert status == WorkItemStatus.PENDING

    @pytest.mark.unit
    def test_future_planned_date_is_pending(self):
        work_item = build_work_item(planned_date=date(2026, 12, 19))

        status = calculate_work_item_status(work_item, [], TODAY)

        assert status == WorkItemStatus.PENDING

    @pytest.mark.unit
    def test_rejected_evidence_does_not_count(self):
        rejected = build_evidence(status=EvidenceStatus.REJECTED)
        work_item = build_work_item(planned_date=date(2026, 12, 17))

        status = calculate_work_item_status(work_item, [rejected], TODAY)

        assert status == WorkItemStatus.LATE

    @pytest.mark.unit
    def test_verified_not_executed_is_neither_completed_nor_observed(self):
        evidence = build_evidence(result=Result.NOT_EXECUTED)
        overdue_work_item = build_work_item(planned_date=date(2026, 12, 17))
        future_work_item = build_work_item(planned_date=date(2026, 12, 19))

        overdue_status = calculate_work_item_status(overdue_work_item, [evidence], TODAY)
        future_status = calculate_work_item_status(future_work_item, [evidence], TODAY)

        assert overdue_status == WorkItemStatus.LATE
        assert future_status == WorkItemStatus.PENDING
