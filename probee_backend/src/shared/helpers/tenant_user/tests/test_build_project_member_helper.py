from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from src.shared.helpers.tenant_user.build_project_member_helper import build_project_member

ALL = ["plan", "evidence", "review", "dashboard", "report", "budget", "users", "assistant"]


def grant(project_id: str, module: str, action: str, day: int, by: str = "Ana"):
    return SimpleNamespace(
        project_id=project_id, module=module, action=action, granted_by=by, granted_at=datetime(2026, 12, day, tzinfo=timezone.utc)
    )


def user(organization: list[tuple[str, str]], grants: list) -> SimpleNamespace:
    return SimpleNamespace(
        id="u1",
        name="Carlos",
        email="carlos@constructora.cl",
        company="Constructora Cordillera Ltda.",
        is_active=True,
        project_permissions=grants,
        granted_permissions=lambda: organization,
    )


class TestBuildProjectMember:
    @pytest.mark.unit
    def test_member_with_organization_and_project_permissions(self):
        member = build_project_member(
            user([("plan", "read"), ("users", "write")], [grant("a", "budget", "read", 1), grant("a", "plan", "write", 3, "Bea"), grant("b", "review", "read", 2)]),
            "a",
            ALL,
        )

        assert member.organization_permissions == {"plan": ["read"]}
        assert member.project_permissions == {"plan": ["write"], "budget": ["read"]}
        assert member.permissions == {"plan": ["read", "write"], "budget": ["read"]}
        assert (member.company, member.granted_by, member.granted_at.day) == ("Constructora Cordillera Ltda.", "Bea", 3)

    @pytest.mark.unit
    def test_nobody_without_project_permissions_there(self):
        assert build_project_member(user([("users", "write")], [grant("b", "plan", "read", 1)]), "a", ALL) is None

    @pytest.mark.unit
    def test_disabled_modules_do_not_count(self):
        assert build_project_member(user([], [grant("a", "budget", "read", 1)]), "a", ["plan"]) is None
