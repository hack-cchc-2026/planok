import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.modules.dashboard.services.get_dashboard_service import GetDashboardService
from src.modules.evidence.repositories.list_evidences_repository import (
    ListEvidencesRepository,
)
from src.modules.project.repositories.find_project_repository import (
    FindProjectRepository,
)
from src.modules.project.repositories.list_work_items_repository import (
    ListWorkItemsRepository,
)
from src.modules.project.repositories.list_zones_repository import ListZonesRepository
from src.modules.report.services.get_report_service import GetReportService
from src.shared.constants.tenant_constants import DEMO_TENANT_ID
from src.shared.enums.flag_enum import Flag
from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.enums.zone_tone_enum import ZoneTone


async def build_report(session_factory: async_sessionmaker[AsyncSession]):
    async with session_factory() as session:
        find_project_repository = FindProjectRepository(session)
        list_work_items_repository = ListWorkItemsRepository(session)
        list_evidences_repository = ListEvidencesRepository(session)
        get_dashboard_service = GetDashboardService(
            find_project_repository,
            list_work_items_repository,
            list_evidences_repository,
        )
        get_report_service = GetReportService(
            get_dashboard_service,
            find_project_repository,
            ListZonesRepository(session),
            list_work_items_repository,
            list_evidences_repository,
        )
        return await get_report_service.execute(DEMO_TENANT_ID, "auditorium", "Marta")


class TestGetReportIntegration:
    @pytest.mark.integration
    async def test_the_seed_gives_the_t1_numbers(self, seeded_session_factory):
        report = await build_report(seeded_session_factory)

        assert (
            report.planned_progress,
            report.actual_progress,
            report.deviation_points,
            report.deviation_days,
        ) == (59, 27, -32, 1.2)

    @pytest.mark.integration
    async def test_late_work_items_match_the_dashboard(self, seeded_session_factory):
        report = await build_report(seeded_session_factory)

        assert [(item.work_item_id, item.days_late) for item in report.late_work_items] == [
            ("P03", 3),
            ("P04", 2),
            ("P06", 1),
            ("P11", 1),
        ]

    @pytest.mark.integration
    async def test_backing_evidence_has_only_completed_work_items_newest_first(self, seeded_session_factory):
        report = await build_report(seeded_session_factory)

        assert [(item.work_item_id, item.reviewed_by) for item in report.backing_evidences] == [
            ("P05", "Dani"),
            ("P13", "Dani"),
            ("P01", "Dani"),
        ]

    @pytest.mark.integration
    async def test_status_counts_add_up_to_the_work_items(self, seeded_session_factory):
        report = await build_report(seeded_session_factory)

        assert (report.status_counts[WorkItemStatus.COMPLETED], sum(report.status_counts.values())) == (3, 15)

    @pytest.mark.integration
    async def test_zones_carry_progress_and_traffic_light(self, seeded_session_factory):
        report = await build_report(seeded_session_factory)

        zones = {zone.zone_id: (zone.actual_pct, zone.tone) for zone in report.zones}
        assert zones["z-access"] == (73, ZoneTone.GREEN)
        assert zones["z-stalls"][1] == ZoneTone.RED

    @pytest.mark.integration
    async def test_findings_include_the_observed_work_item_and_every_flag_has_an_explanation(
        self, seeded_session_factory
    ):
        report = await build_report(seeded_session_factory)

        assert ("P03", None) in [(finding.work_item_id, finding.flag) for finding in report.findings]
        assert all(finding.explanation for finding in report.findings)
        assert all(finding.flag in Flag for finding in report.findings if finding.flag is not None)
