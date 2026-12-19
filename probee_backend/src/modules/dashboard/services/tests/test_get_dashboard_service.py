from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.dashboard.services.get_dashboard_service import GetDashboardService
from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.enums.work_item_status_note_enum import WorkItemStatusNote
from src.shared.helpers.seed.load_seed_data_helper import load_seed_data


def build_service(seed, project) -> GetDashboardService:
    find_project_repository = AsyncMock()
    find_project_repository.execute.return_value = project

    list_work_items_repository = AsyncMock()
    list_work_items_repository.execute.return_value = seed.work_items

    list_evidences_repository = AsyncMock()
    list_evidences_repository.execute.return_value = seed.evidences

    return GetDashboardService(
        find_project_repository,
        list_work_items_repository,
        list_evidences_repository,
    )


class TestGetDashboardService:
    @pytest.mark.unit
    async def test_builds_the_dashboard_from_the_seed_data(self):
        seed = load_seed_data()
        project = SimpleNamespace(
            id=seed.project.id,
            name=seed.project.name,
            simulated_today=seed.project.simulated_today,
            geofence_lat=seed.project.geofence.lat,
            geofence_lon=seed.project.geofence.lon,
            geofence_radius_m=seed.project.geofence.radius_m,
        )
        service = build_service(seed, project)

        dashboard = await service.execute("tenant-1")

        assert dashboard.planned_progress == 59
        assert dashboard.actual_progress == 27
        assert dashboard.deviation_points == -32
        assert dashboard.deviation_days == 1.2
        assert [item.work_item_id for item in dashboard.late_work_items] == ["P03", "P04", "P06", "P11"]
        assert dashboard.statuses["P13"] == WorkItemStatus.COMPLETED
        assert dashboard.statuses["P03"] == WorkItemStatus.LATE
        assert dashboard.status_notes == {"P03": [WorkItemStatusNote.IN_REVIEW]}

    @pytest.mark.unit
    async def test_raises_not_found_without_a_project(self):
        service = build_service(load_seed_data(), None)

        with pytest.raises(NotFoundException):
            await service.execute("tenant-1")
