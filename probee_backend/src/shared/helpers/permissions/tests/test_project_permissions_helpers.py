import pytest

from src.shared.helpers.permissions.merge_permissions_helper import merge_permissions
from src.shared.helpers.permissions.resolve_project_permissions_helper import resolve_project_permissions
from src.shared.helpers.project.filter_visible_projects_helper import filter_visible_projects
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction


def principal(permissions: dict, project_permissions: dict) -> TenantPrincipalSchema:
    return TenantPrincipalSchema(
        user_id="u1",
        tenant_id="t1",
        tenant_slug="demo",
        tenant_name="Demo",
        name="Ernesto",
        email="ernesto@andes.cl",
        enabled_modules=[module.value for module in Module],
        permissions=permissions,
        project_permissions=project_permissions,
    )


class Project:
    def __init__(self, project_id: str):
        self.id = project_id


class TestProjectPermissionHelpers:
    @pytest.mark.unit
    def test_merge_keeps_the_catalog_order_and_skips_empty_modules(self):
        merged = merge_permissions({"budget": ["read"], "plan": ["write"]}, {"plan": ["read"], "report": []})

        assert merged == {"plan": ["read", "write"], "budget": ["read"]}

    @pytest.mark.unit
    def test_project_permissions_only_keep_enabled_project_modules(self):
        resolved = resolve_project_permissions(
            {"p2": [("plan", "read"), ("users", "write"), ("budget", "read")], "p3": [("mcp", "read")]},
            ["plan", "users", "mcp"],
        )

        assert resolved == {"p2": {"plan": ["read"]}}

    @pytest.mark.unit
    def test_filter_visible_projects(self):
        projects = [Project("a"), Project("b")]

        assert [project.id for project in filter_visible_projects(projects, None)] == ["a", "b"]
        assert [project.id for project in filter_visible_projects(projects, {"b"})] == ["b"]


class TestPrincipalInAProject:
    @pytest.mark.unit
    def test_for_project_adds_that_project_only_and_can_be_scoped_again(self):
        person = principal({"report": ["read"]}, {"p2": {"budget": ["read"]}, "p3": {"plan": ["read"]}})

        in_p2 = person.for_project("p2")
        in_p3 = in_p2.for_project("p3")

        assert in_p2.permissions == {"report": ["read"], "budget": ["read"]}
        assert in_p3.permissions == {"plan": ["read"], "report": ["read"]}
        assert (in_p3.project_id, in_p3.base_permissions()) == ("p3", {"report": ["read"]})

    @pytest.mark.unit
    def test_someone_without_organization_project_permissions_sees_only_their_projects(self):
        external = principal({"assistant": ["read"]}, {"p2": {"plan": ["read"]}})
        internal = principal({"dashboard": ["read"]}, {"p2": {"budget": ["read"]}})

        assert external.visible_project_ids() == {"p2"}
        assert (external.can_see_project("p2"), external.can_see_project("p1")) == (True, False)
        assert internal.visible_project_ids() is None
        assert external.has_permission_in_some_project(Module.PLAN, PermissionAction.READ)
        assert not external.has_permission(Module.PLAN, PermissionAction.READ)
