import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.exceptions.forbidden_exception_handler import forbidden_exception_handler
from src.core.exceptions.not_found_exception import NotFoundException
from src.core.exceptions.not_found_exception_handler import not_found_exception_handler
from src.core.guards.get_current_tenant_user_guard import get_current_tenant_user
from src.core.guards.require_project_permission_guard import (
    require_any_permission_in_some_project,
    require_project_permission,
)
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


def build_principal(permissions: dict, project_permissions: dict) -> TenantPrincipalSchema:
    return TenantPrincipalSchema(
        user_id="u1",
        tenant_id="t1",
        tenant_slug="demo",
        tenant_name="Demo",
        name="Carlos",
        email="carlos@constructora.cl",
        company="Constructora Cordillera Ltda.",
        enabled_modules=[module.value for module in Module],
        permissions=permissions,
        project_permissions=project_permissions,
    )


def build_client(principal: TenantPrincipalSchema) -> TestClient:
    app = FastAPI()
    app.add_exception_handler(ForbiddenException, forbidden_exception_handler)
    app.add_exception_handler(NotFoundException, not_found_exception_handler)
    app.dependency_overrides[get_current_tenant_user] = lambda: principal

    @app.get("/projects/{project_id}/budget")
    async def project_budget(
        actor: TenantPrincipalSchema = Depends(require_project_permission(Module.BUDGET, PermissionAction.READ)),
    ) -> dict:
        return {"project": actor.project_id, "permissions": actor.permissions}

    @app.get("/projects")
    async def projects(
        actor: TenantPrincipalSchema = Depends(
            require_any_permission_in_some_project((Module.PLAN, PermissionAction.READ))
        ),
    ) -> dict:
        return {"name": actor.name}

    return TestClient(app)


class TestRequireProjectPermission:
    @pytest.mark.unit
    def test_the_route_gets_the_organization_and_project_permissions(self):
        client = build_client(build_principal({}, {"a": {"plan": ["read"], "budget": ["read"]}, "b": {"plan": ["read"]}}))

        allowed = client.get("/projects/a/budget")

        assert allowed.json() == {"project": "a", "permissions": {"plan": ["read"], "budget": ["read"]}}
        assert client.get("/projects/b/budget").status_code == 403
        # Donde no tiene ningún permiso, el proyecto no existe para la persona.
        assert client.get("/projects/c/budget").status_code == 404
        assert client.get("/projects").status_code == 200

    @pytest.mark.unit
    def test_organization_permissions_count_in_every_project(self):
        client = build_client(build_principal({"plan": ["read"], "budget": ["read"]}, {}))

        assert client.get("/projects/c/budget").status_code == 200

    @pytest.mark.unit
    def test_listing_projects_needs_the_permission_somewhere(self):
        client = build_client(build_principal({"assistant": ["read"]}, {}))

        assert client.get("/projects").status_code == 403
