import pytest

from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.helpers.rules.find_current_evidence_helper import find_current_evidence
from src.shared.helpers.rules.tests.rules_support import (
    build_evidence,
    build_instant,
    build_photo,
)


class TestFindCurrentEvidence:
    @pytest.mark.unit
    def test_returns_none_without_verified_evidences(self):
        pending_evidence = build_evidence(status=EvidenceStatus.PENDING)

        assert find_current_evidence([pending_evidence]) is None

    @pytest.mark.unit
    def test_returns_the_verified_evidence_captured_last(self):
        older = build_evidence("E1", photos=[build_photo("a", build_instant(10))])
        newer = build_evidence("E2", photos=[build_photo("b", build_instant(12))])

        assert find_current_evidence([newer, older]) == newer

    @pytest.mark.unit
    def test_ignores_rejected_and_pending_evidences(self):
        verified = build_evidence("E1", photos=[build_photo("a", build_instant(10))])
        rejected = build_evidence(
            "E2",
            status=EvidenceStatus.REJECTED,
            photos=[build_photo("b", build_instant(12))],
        )
        pending = build_evidence(
            "E3",
            status=EvidenceStatus.PENDING,
            photos=[build_photo("c", build_instant(14))],
        )

        assert find_current_evidence([verified, rejected, pending]) == verified
