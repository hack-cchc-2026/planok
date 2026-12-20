import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.dashboard.services.get_dashboard_service import GetDashboardService
from src.modules.evidence.repositories.find_evidence_by_id_repository import (
    FindEvidenceByIdRepository,
)
from src.modules.evidence.repositories.list_evidences_repository import (
    ListEvidencesRepository,
)
from src.modules.evidence.repositories.update_evidence_review_repository import (
    UpdateEvidenceReviewRepository,
)
from src.modules.evidence.services.review_evidence_service import ReviewEvidenceService
from src.modules.project.repositories.find_project_repository import (
    FindProjectRepository,
)
from src.modules.project.repositories.find_work_item_by_id_repository import FindWorkItemByIdRepository
from src.modules.project.repositories.list_work_items_repository import (
    ListWorkItemsRepository,
)
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.enums.work_item_status_note_enum import WorkItemStatusNote
from src.core.guards.tests.role_headers_support import principal_for
from src.shared.constants.tenant_constants import DEMO_TENANT_ID
from src.shared.schemas.dashboard_schema import DashboardSchema
from src.shared.enums.result_enum import Result
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.review_evidence_schema import ReviewEvidenceSchema

REVIEWER = principal_for("revisor", "Dani")
SEED_PROJECT_ID = "auditorium"
PENDING_COMPLIES_EVIDENCE_ID = "E5"
PENDING_COMPLIES_WORK_ITEM_ID = "P07"
PENDING_OBSERVED_EVIDENCE_ID = "E4"
PENDING_OBSERVED_WORK_ITEM_ID = "P03"


async def review(
    session_factory: async_sessionmaker[AsyncSession],
    evidence_id: str,
    status: EvidenceStatus,
    rejection_reason: str | None = None,
    result: Result | None = None,
) -> EvidenceSchema:
    async with session_factory() as session:
        review_evidence_service = ReviewEvidenceService(
            FindEvidenceByIdRepository(session),
            FindProjectRepository(session),
            UpdateEvidenceReviewRepository(session),
            FindWorkItemByIdRepository(session),
        )

        return await review_evidence_service.execute(
            SEED_PROJECT_ID,
            evidence_id,
            REVIEWER,
            ReviewEvidenceSchema(status=status, rejection_reason=rejection_reason, result=result),
        )


async def read_evidence(session_factory: async_sessionmaker[AsyncSession], evidence_id: str) -> EvidenceSchema:
    async with session_factory() as session:
        evidence_model = await FindEvidenceByIdRepository(session).execute(DEMO_TENANT_ID, SEED_PROJECT_ID, evidence_id)

        return EvidenceSchema.model_validate(evidence_model)


async def read_dashboard(session_factory: async_sessionmaker[AsyncSession]) -> DashboardSchema:
    async with session_factory() as session:
        get_dashboard_service = GetDashboardService(
            FindProjectRepository(session),
            ListWorkItemsRepository(session),
            ListEvidencesRepository(session),
        )
        return await get_dashboard_service.execute(DEMO_TENANT_ID, SEED_PROJECT_ID)


async def read_statuses(session_factory: async_sessionmaker[AsyncSession]) -> dict[str, WorkItemStatus]:
    dashboard = await read_dashboard(session_factory)

    return dashboard.statuses


class TestReviewEvidenceIntegration:
    @pytest.mark.integration
    async def test_verifying_persists_the_reviewer_and_the_simulated_date(self, seeded_session_factory):
        await review(seeded_session_factory, PENDING_COMPLIES_EVIDENCE_ID, EvidenceStatus.VERIFIED)

        evidence = await read_evidence(seeded_session_factory, PENDING_COMPLIES_EVIDENCE_ID)

        assert (evidence.status, evidence.reviewed_by, evidence.reviewed_at.date().isoformat()) == (
            EvidenceStatus.VERIFIED,
            "Dani",
            "2026-12-18",
        )

    @pytest.mark.integration
    async def test_verifying_a_complying_evidence_completes_the_work_item(self, seeded_session_factory):
        statuses_before = await read_statuses(seeded_session_factory)

        await review(seeded_session_factory, PENDING_COMPLIES_EVIDENCE_ID, EvidenceStatus.VERIFIED)
        statuses_after = await read_statuses(seeded_session_factory)

        assert (
            statuses_before[PENDING_COMPLIES_WORK_ITEM_ID],
            statuses_after[PENDING_COMPLIES_WORK_ITEM_ID],
        ) == (WorkItemStatus.IN_REVIEW, WorkItemStatus.COMPLETED)

    @pytest.mark.integration
    async def test_verifying_an_observed_evidence_keeps_the_overdue_work_item_late_and_observed(
        self, seeded_session_factory
    ):
        await review(seeded_session_factory, PENDING_OBSERVED_EVIDENCE_ID, EvidenceStatus.VERIFIED)

        dashboard = await read_dashboard(seeded_session_factory)

        assert (
            dashboard.statuses[PENDING_OBSERVED_WORK_ITEM_ID],
            dashboard.status_notes[PENDING_OBSERVED_WORK_ITEM_ID],
        ) == (WorkItemStatus.LATE, [WorkItemStatusNote.OBSERVED])

    @pytest.mark.integration
    async def test_reopening_returns_the_work_item_to_review_and_clears_the_review(self, seeded_session_factory):
        await review(seeded_session_factory, PENDING_COMPLIES_EVIDENCE_ID, EvidenceStatus.VERIFIED)

        await review(seeded_session_factory, PENDING_COMPLIES_EVIDENCE_ID, EvidenceStatus.PENDING)
        evidence = await read_evidence(seeded_session_factory, PENDING_COMPLIES_EVIDENCE_ID)
        statuses = await read_statuses(seeded_session_factory)

        assert (
            evidence.status,
            evidence.reviewed_by,
            evidence.reviewed_at,
            statuses[PENDING_COMPLIES_WORK_ITEM_ID],
        ) == (EvidenceStatus.PENDING, None, None, WorkItemStatus.IN_REVIEW)

    @pytest.mark.integration
    async def test_rejecting_stores_the_reason_and_does_not_complete_the_work_item(self, seeded_session_factory):
        await review(
            seeded_session_factory,
            PENDING_COMPLIES_EVIDENCE_ID,
            EvidenceStatus.REJECTED,
            "  Foto borrosa  ",
        )

        evidence = await read_evidence(seeded_session_factory, PENDING_COMPLIES_EVIDENCE_ID)
        statuses = await read_statuses(seeded_session_factory)

        assert (evidence.status, evidence.rejection_reason, statuses[PENDING_COMPLIES_WORK_ITEM_ID]) == (
            EvidenceStatus.REJECTED,
            "Foto borrosa",
            WorkItemStatus.PENDING,
        )

    @pytest.mark.integration
    async def test_a_verified_evidence_can_be_rejected_and_back_clearing_the_reason(self, seeded_session_factory):
        await review(seeded_session_factory, PENDING_COMPLIES_EVIDENCE_ID, EvidenceStatus.VERIFIED)
        await review(seeded_session_factory, PENDING_COMPLIES_EVIDENCE_ID, EvidenceStatus.REJECTED, "Error")

        await review(seeded_session_factory, PENDING_COMPLIES_EVIDENCE_ID, EvidenceStatus.VERIFIED)
        evidence = await read_evidence(seeded_session_factory, PENDING_COMPLIES_EVIDENCE_ID)

        assert (evidence.status, evidence.rejection_reason) == (EvidenceStatus.VERIFIED, None)

    @pytest.mark.integration
    @pytest.mark.parametrize("reason", [None, "", "   "])
    async def test_rejecting_without_a_reason_changes_nothing(self, seeded_session_factory, reason):
        before = await read_evidence(seeded_session_factory, PENDING_COMPLIES_EVIDENCE_ID)

        with pytest.raises(BadRequestException) as error:
            await review(seeded_session_factory, PENDING_COMPLIES_EVIDENCE_ID, EvidenceStatus.REJECTED, reason)

        after = await read_evidence(seeded_session_factory, PENDING_COMPLIES_EVIDENCE_ID)
        assert (error.value.field, after) == ("rejectionReason", before)

    @pytest.mark.integration
    async def test_requesting_the_current_status_is_a_conflict(self, seeded_session_factory):
        with pytest.raises(ConflictException):
            await review(seeded_session_factory, PENDING_COMPLIES_EVIDENCE_ID, EvidenceStatus.PENDING)

    @pytest.mark.integration
    async def test_reviewing_never_changes_the_flags(self, seeded_session_factory):
        before = await read_evidence(seeded_session_factory, PENDING_COMPLIES_EVIDENCE_ID)

        await review(seeded_session_factory, PENDING_COMPLIES_EVIDENCE_ID, EvidenceStatus.REJECTED, "Motivo")
        after = await read_evidence(seeded_session_factory, PENDING_COMPLIES_EVIDENCE_ID)

        assert after.flags == before.flags

    @pytest.mark.integration
    async def test_an_unknown_evidence_is_not_found(self, seeded_session_factory):
        with pytest.raises(NotFoundException):
            await review(seeded_session_factory, "E-none", EvidenceStatus.VERIFIED)

    @pytest.mark.integration
    async def test_confirming_an_observed_evidence_as_complies_completes_the_work_item_and_keeps_the_declared_result(
        self, seeded_session_factory
    ):
        await review(
            seeded_session_factory, PENDING_OBSERVED_EVIDENCE_ID, EvidenceStatus.VERIFIED, result=Result.COMPLIES
        )

        evidence = await read_evidence(seeded_session_factory, PENDING_OBSERVED_EVIDENCE_ID)
        statuses = await read_statuses(seeded_session_factory)

        assert (evidence.result, evidence.declared_result, statuses[PENDING_OBSERVED_WORK_ITEM_ID]) == (
            Result.COMPLIES,
            Result.OBSERVED,
            WorkItemStatus.COMPLETED,
        )
