from datetime import date, datetime, timezone

import pytest

from src.shared.helpers.project.resolve_project_today_helper import resolve_project_today
from src.shared.schemas.geofence_schema import GeofenceSchema
from src.shared.schemas.project_schema import ProjectSchema


def build_project(cutoff_date: date | None) -> ProjectSchema:
    return ProjectSchema(
        id="p1",
        name="Obra",
        cutoff_date=cutoff_date,
        geofence=GeofenceSchema(lat=0, lon=0, radius_m=150),
    )


class TestResolveProjectToday:
    @pytest.mark.unit
    def test_uses_the_cutoff_date_when_the_project_has_one(self):
        now = datetime(2027, 3, 1, 15, 0, tzinfo=timezone.utc)

        assert resolve_project_today(build_project(date(2026, 12, 18)), now) == date(2026, 12, 18)

    @pytest.mark.unit
    @pytest.mark.parametrize(
        ("now", "today"),
        [
            # Verano (UTC-3): a las 02:59 UTC todavía es el día anterior en Santiago.
            (datetime(2026, 12, 19, 2, 59, tzinfo=timezone.utc), date(2026, 12, 18)),
            (datetime(2026, 12, 19, 3, 0, tzinfo=timezone.utc), date(2026, 12, 19)),
            # Invierno (UTC-4).
            (datetime(2026, 7, 10, 3, 30, tzinfo=timezone.utc), date(2026, 7, 9)),
            (datetime(2026, 7, 10, 4, 0, tzinfo=timezone.utc), date(2026, 7, 10)),
        ],
    )
    def test_without_cutoff_date_uses_today_in_santiago(self, now, today):
        assert resolve_project_today(build_project(None), now) == today
