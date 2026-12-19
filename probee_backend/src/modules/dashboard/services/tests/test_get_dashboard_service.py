from datetime import datetime, timezone
from unittest.mock import AsyncMock

import pytest

from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.dashboard.services.get_dashboard_service import GetDashboardService
from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.enums.work_item_status_note_enum import WorkItemStatusNote
from src.shared.helpers.project.tests.project_support import build_project_model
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
        service = build_service(seed, build_project_model())

        dashboard = await service.execute("tenant-1", "auditorium")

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
            await service.execute("tenant-1", "missing")

    @pytest.mark.unit
    async def test_reads_only_the_requested_project(self):
        seed = load_seed_data()
        service = build_service(seed, build_project_model())

        await service.execute("tenant-1", "auditorium")

        service.find_project_repository.execute.assert_awaited_once_with("tenant-1", "auditorium")
        service.list_work_items_repository.execute.assert_awaited_once_with("tenant-1", "auditorium")
        service.list_evidences_repository.execute.assert_awaited_once_with("tenant-1", "auditorium")

    @pytest.mark.unit
    async def test_without_cutoff_date_uses_today_in_chile(self):
        seed = load_seed_data()
        service = build_service(seed, build_project_model(cutoff_date=None))
        # 19 de diciembre a la 01:00 UTC es todavía el 18 en Santiago (UTC-3 en verano).
        now = datetime(2026, 12, 19, 1, 0, tzinfo=timezone.utc)

        dashboard = await service.execute("tenant-1", "auditorium", now)

        assert (dashboard.planned_progress, dashboard.actual_progress) == (59, 27)
        assert [(item.work_item_id, item.days_late) for item in dashboard.late_work_items][0] == ("P03", 3)
