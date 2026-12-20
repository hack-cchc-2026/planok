from datetime import date, datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.evidence.services.review_evidence_service import ReviewEvidenceService
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.result_enum import Result
from src.shared.helpers.project.tests.project_support import build_project_model
from src.core.guards.tests.role_headers_support import principal_for
from src.shared.schemas.review_evidence_schema import ReviewEvidenceSchema

ACTOR = principal_for("revisor", "Dani")
PROJECT = build_project_model(cutoff_date=date(2026, 12, 18))


def build_evidence_model(status: str = "pendiente") -> SimpleNamespace:
    return SimpleNamespace(
        id="E5",
        work_item_id="P07",
        auditor="Nico",
        photos=[],
        result="cumple",
        criteria_met=[],
        comment="",
        flags=["fuera_de_zona"],
        status=status,
        registered_at=datetime(2026, 12, 18, tzinfo=timezone.utc),
        reviewed_by=None,
        reviewed_at=None,
        rejection_reason=None,
        declared_result=None,
    )


async def apply_review(evidence: SimpleNamespace, review) -> SimpleNamespace:
    evidence.status = review.status.value
    evidence.reviewed_by = review.reviewed_by
    evidence.reviewed_at = review.reviewed_at
    evidence.rejection_reason = review.rejection_reason
    if review.result is not None:
        evidence.declared_result = evidence.declared_result or evidence.result
        evidence.result = review.result.value
    if review.criteria_met is not None:
        evidence.criteria_met = review.criteria_met

    return evidence


def build_service(evidence: SimpleNamespace | None, project: SimpleNamespace | None):
    find_evidence_by_id_repository = AsyncMock()
    find_evidence_by_id_repository.execute.return_value = evidence
    find_project_repository = AsyncMock()
    find_project_repository.execute.return_value = project
    update_evidence_review_repository = AsyncMock()
    update_evidence_review_repository.execute.side_effect = apply_review
    find_work_item_by_id_repository = AsyncMock()
    find_work_item_by_id_repository.execute.return_value = SimpleNamespace(criteria=["Alineadas", "Cierre firme"])
    service = ReviewEvidenceService(
        find_evidence_by_id_repository,
        find_project_repository,
        update_evidence_review_repository,
        find_work_item_by_id_repository,
    )

    return service, update_evidence_review_repository


class TestReviewEvidenceService:
    @pytest.mark.unit
    async def test_verifying_returns_the_evidence_reviewed_by_the_actor(self):
        service, _ = build_service(build_evidence_model(), PROJECT)

        evidence = await service.execute("auditorium", "E5", ACTOR, ReviewEvidenceSchema(status=EvidenceStatus.VERIFIED))

        assert (evidence.status, evidence.reviewed_by, evidence.reviewed_at.date()) == (
            EvidenceStatus.VERIFIED,
            "Dani",
            date(2026, 12, 18),
        )

    @pytest.mark.unit
    async def test_flags_are_returned_unchanged(self):
        service, _ = build_service(build_evidence_model(), PROJECT)

        evidence = await service.execute("auditorium", "E5", ACTOR, ReviewEvidenceSchema(status=EvidenceStatus.VERIFIED))

        assert [flag.value for flag in evidence.flags] == ["fuera_de_zona"]

    @pytest.mark.unit
    async def test_a_missing_evidence_is_not_found(self):
        service, _ = build_service(None, PROJECT)

        with pytest.raises(NotFoundException):
            await service.execute("auditorium", "X", ACTOR, ReviewEvidenceSchema(status=EvidenceStatus.VERIFIED))

    @pytest.mark.unit
    async def test_a_missing_project_is_not_found(self):
        service, _ = build_service(build_evidence_model(), None)

        with pytest.raises(NotFoundException):
            await service.execute("auditorium", "E5", ACTOR, ReviewEvidenceSchema(status=EvidenceStatus.VERIFIED))

    @pytest.mark.unit
    async def test_a_rejection_without_reason_does_not_write(self):
        service, update_evidence_review_repository = build_service(build_evidence_model(), PROJECT)

        with pytest.raises(BadRequestException):
            await service.execute("auditorium", "E5", ACTOR, ReviewEvidenceSchema(status=EvidenceStatus.REJECTED))

        update_evidence_review_repository.execute.assert_not_awaited()

    @pytest.mark.unit
    async def test_the_same_status_is_a_conflict_that_does_not_write(self):
        service, update_evidence_review_repository = build_service(build_evidence_model("verificada"), PROJECT)

        with pytest.raises(ConflictException):
            await service.execute("auditorium", "E5", ACTOR, ReviewEvidenceSchema(status=EvidenceStatus.VERIFIED))

        update_evidence_review_repository.execute.assert_not_awaited()


class TestReviewEvidenceResultOverride:
    @pytest.mark.unit
    async def test_confirming_with_complies_closes_an_observed_evidence_and_keeps_what_the_auditor_declared(self):
        observed = build_evidence_model()
        observed.result = "observado"
        observed.criteria_met = ["Alineadas"]
        service, _ = build_service(observed, PROJECT)

        evidence = await service.execute(
            "auditorium", "E5", ACTOR, ReviewEvidenceSchema(status=EvidenceStatus.VERIFIED, result=Result.COMPLIES)
        )

        assert (evidence.status, evidence.result, evidence.declared_result) == (
            EvidenceStatus.VERIFIED,
            Result.COMPLIES,
            Result.OBSERVED,
        )
        assert evidence.criteria_met == ["Alineadas", "Cierre firme"]

    @pytest.mark.unit
    async def test_the_same_result_changes_nothing_and_declares_nothing(self):
        service, _ = build_service(build_evidence_model(), PROJECT)

        evidence = await service.execute(
            "auditorium", "E5", ACTOR, ReviewEvidenceSchema(status=EvidenceStatus.VERIFIED, result=Result.COMPLIES)
        )

        assert (evidence.result, evidence.declared_result) == (Result.COMPLIES, None)

    @pytest.mark.unit
    async def test_a_result_is_refused_when_rejecting_and_does_not_write(self):
        service, update_evidence_review_repository = build_service(build_evidence_model(), PROJECT)

        with pytest.raises(BadRequestException):
            await service.execute(
                "auditorium",
                "E5",
                ACTOR,
                ReviewEvidenceSchema(status=EvidenceStatus.REJECTED, rejection_reason="Foto borrosa", result=Result.OBSERVED),
            )

        update_evidence_review_repository.execute.assert_not_awaited()
