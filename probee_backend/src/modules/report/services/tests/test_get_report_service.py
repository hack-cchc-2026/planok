from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.dashboard.services.get_dashboard_service import GetDashboardService
from src.modules.report.services.get_report_service import GetReportService
from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.enums.work_item_status_note_enum import WorkItemStatusNote
from src.shared.enums.zone_tone_enum import ZoneTone
from src.shared.helpers.seed.load_seed_data_helper import load_seed_data


def build_project(seed) -> SimpleNamespace:
    return SimpleNamespace(
        id=seed.project.id,
        name=seed.project.name,
        simulated_today=seed.project.simulated_today,
        geofence_lat=seed.project.geofence.lat,
        geofence_lon=seed.project.geofence.lon,
        geofence_radius_m=seed.project.geofence.radius_m,
    )


def build_service(seed, project) -> GetReportService:
    find_project_repository = AsyncMock()
    find_project_repository.execute.return_value = project
    list_zones_repository = AsyncMock()
    list_zones_repository.execute.return_value = seed.zones
    list_work_items_repository = AsyncMock()
    list_work_items_repository.execute.return_value = seed.work_items
    list_evidences_repository = AsyncMock()
    list_evidences_repository.execute.return_value = seed.evidences
    get_dashboard_service = GetDashboardService(
        find_project_repository,
        list_work_items_repository,
        list_evidences_repository,
    )
    return GetReportService(
        get_dashboard_service,
        find_project_repository,
        list_zones_repository,
        list_work_items_repository,
        list_evidences_repository,
    )


class TestGetReportService:
    @pytest.mark.unit
    async def test_matches_the_seed_numbers_of_the_dashboard(self):
        seed = load_seed_data()
        service = build_service(seed, build_project(seed))

        report = await service.execute("t1", "Marta")

        assert (
            report.planned_progress,
            report.actual_progress,
            report.deviation_points,
            report.deviation_days,
            report.generated_by,
            report.simulated_today,
        ) == (59, 27, -32, 1.2, "Marta", seed.project.simulated_today)

    @pytest.mark.unit
    async def test_late_work_items_and_statuses_come_from_the_dashboard_rules(self):
        seed = load_seed_data()
        service = build_service(seed, build_project(seed))

        report = await service.execute("t1", "Marta")

        assert [item.work_item_id for item in report.late_work_items] == ["P03", "P04", "P06", "P11"]
        assert report.status_counts == {
            WorkItemStatus.COMPLETED: 3,
            WorkItemStatus.OBSERVED: 0,
            WorkItemStatus.IN_REVIEW: 3,
            WorkItemStatus.LATE: 4,
            WorkItemStatus.PENDING: 5,
        }
        assert sum(report.status_counts.values()) == len(seed.work_items)
        assert report.status_notes == {"P03": [WorkItemStatusNote.IN_REVIEW]}

    @pytest.mark.unit
    async def test_backing_evidence_is_the_completed_work_items_newest_first(self):
        seed = load_seed_data()
        service = build_service(seed, build_project(seed))

        report = await service.execute("t1", "Marta")

        assert [item.work_item_id for item in report.backing_evidences] == ["P05", "P13", "P01"]

    @pytest.mark.unit
    async def test_zone_with_a_late_work_item_is_red(self):
        seed = load_seed_data()
        service = build_service(seed, build_project(seed))

        report = await service.execute("t1", "Marta")

        tones = {zone.zone_id: zone.tone for zone in report.zones}
        late_counts = {zone.zone_id: zone.late_count for zone in report.zones}
        assert (tones["z-stalls"], tones["z-access"]) == (ZoneTone.RED, ZoneTone.GREEN)
        assert late_counts["z-stalls"] == 3

    @pytest.mark.unit
    async def test_raises_not_found_without_a_project(self):
        service = build_service(load_seed_data(), None)

        with pytest.raises(NotFoundException):
            await service.execute("t1", "Marta")
