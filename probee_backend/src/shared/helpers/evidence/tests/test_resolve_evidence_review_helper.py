from datetime import date, datetime, timezone

import pytest

from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.conflict_exception import ConflictException
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.helpers.evidence.build_reviewed_at_helper import build_reviewed_at
from src.shared.helpers.evidence.resolve_evidence_review_helper import (
    resolve_evidence_review,
)
from src.shared.schemas.review_evidence_schema import ReviewEvidenceSchema

TODAY = date(2026, 12, 18)
NOW = datetime(2026, 12, 25, 14, 30, 5, tzinfo=timezone.utc)


def resolve(current: EvidenceStatus, requested: EvidenceStatus, reason: str | None = None):
    return resolve_evidence_review(
        current,
        ReviewEvidenceSchema(status=requested, rejection_reason=reason),
        "Dani",
        TODAY,
        NOW,
    )


class TestBuildReviewedAtHelper:
    @pytest.mark.unit
    def test_uses_the_simulated_date_with_the_real_time(self):
        reviewed_at = build_reviewed_at(TODAY, NOW)

        assert reviewed_at == datetime(2026, 12, 18, 14, 30, 5, tzinfo=timezone.utc)


class TestResolveEvidenceReviewHelper:
    @pytest.mark.unit
    def test_verifying_stores_the_reviewer_and_the_date(self):
        review = resolve(EvidenceStatus.PENDING, EvidenceStatus.VERIFIED)

        assert (review.status, review.reviewed_by, review.reviewed_at.date()) == (
            EvidenceStatus.VERIFIED,
            "Dani",
            TODAY,
        )

    @pytest.mark.unit
    def test_verifying_clears_the_rejection_reason(self):
        review = resolve(EvidenceStatus.REJECTED, EvidenceStatus.VERIFIED, "Foto borrosa")

        assert review.rejection_reason is None

    @pytest.mark.unit
    def test_rejecting_stores_the_trimmed_reason(self):
        review = resolve(EvidenceStatus.PENDING, EvidenceStatus.REJECTED, "  Foto borrosa  ")

        assert review.rejection_reason == "Foto borrosa"

    @pytest.mark.unit
    def test_rejecting_accepts_a_reason_of_exactly_200_characters(self):
        review = resolve(EvidenceStatus.PENDING, EvidenceStatus.REJECTED, "x" * 200)

        assert len(review.rejection_reason) == 200

    @pytest.mark.unit
    @pytest.mark.parametrize("reason", [None, "", "   "])
    def test_rejecting_without_a_reason_names_the_field(self, reason: str | None):
        with pytest.raises(BadRequestException) as error:
            resolve(EvidenceStatus.PENDING, EvidenceStatus.REJECTED, reason)

        assert error.value.field == "rejectionReason"

    @pytest.mark.unit
    def test_rejecting_with_a_reason_over_200_characters_names_the_field(self):
        with pytest.raises(BadRequestException) as error:
            resolve(EvidenceStatus.PENDING, EvidenceStatus.REJECTED, "x" * 201)

        assert error.value.field == "rejectionReason"

    @pytest.mark.unit
    @pytest.mark.parametrize("current", [EvidenceStatus.VERIFIED, EvidenceStatus.REJECTED])
    def test_reopening_clears_every_review_field(self, current: EvidenceStatus):
        review = resolve(current, EvidenceStatus.PENDING)

        assert (review.reviewed_by, review.reviewed_at, review.rejection_reason) == (None, None, None)

    @pytest.mark.unit
    @pytest.mark.parametrize(
        ("current", "requested"),
        [
            (EvidenceStatus.VERIFIED, EvidenceStatus.REJECTED),
            (EvidenceStatus.REJECTED, EvidenceStatus.VERIFIED),
        ],
    )
    def test_a_decision_can_change_to_the_opposite_one(self, current, requested):
        review = resolve(current, requested, "Motivo")

        assert review.status == requested

    @pytest.mark.unit
    @pytest.mark.parametrize("status", list(EvidenceStatus))
    def test_requesting_the_current_status_is_a_conflict(self, status: EvidenceStatus):
        with pytest.raises(ConflictException):
            resolve(status, status, "Motivo")

    @pytest.mark.unit
    def test_a_conflict_wins_over_a_missing_reason(self):
        with pytest.raises(ConflictException):
            resolve(EvidenceStatus.REJECTED, EvidenceStatus.REJECTED)
