from datetime import datetime, timezone

import pytest

from src.shared.helpers.project.pick_default_project_helper import pick_default_project
from src.shared.helpers.project.tests.project_support import build_project_model


def created(day: int) -> datetime:
    return datetime(2026, 12, day, tzinfo=timezone.utc)


class TestPickDefaultProject:
    @pytest.mark.unit
    def test_picks_the_first_active_project_by_creation_date(self):
        projects = [
            build_project_model(id="draft", status="borrador", created_at=created(1)),
            build_project_model(id="late", status="activo", created_at=created(5)),
            build_project_model(id="early", status="activo", created_at=created(3)),
            build_project_model(id="archived", status="archivado", created_at=created(2)),
        ]

        assert pick_default_project(projects).id == "early"

    @pytest.mark.unit
    def test_breaks_ties_by_id(self):
        projects = [
            build_project_model(id="b", created_at=created(1)),
            build_project_model(id="a", created_at=created(1)),
        ]

        assert pick_default_project(projects).id == "a"

    @pytest.mark.unit
    def test_returns_none_without_active_projects(self):
        projects = [build_project_model(status="borrador"), build_project_model(status="archivado")]

        assert pick_default_project(projects) is None
        assert pick_default_project([]) is None
