import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.exceptions.forbidden_exception_handler import forbidden_exception_handler
from src.core.guards.get_current_tenant_user_guard import get_current_tenant_user
from src.core.guards.require_permission_guard import (
    require_any_permission,
    require_permission,
)
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


def build_principal(permissions: dict[str, list[str]]) -> TenantPrincipalSchema:
    return TenantPrincipalSchema(
        user_id="u1",
        tenant_id="t1",
        tenant_slug="demo",
        tenant_name="Demo",
        name="Dani",
        email="dani@demo.probee.cl",
        enabled_modules=list(permissions),
        permissions=permissions,
    )


def build_client(principal: TenantPrincipalSchema) -> TestClient:
    app = FastAPI()
    app.add_exception_handler(ForbiddenException, forbidden_exception_handler)
    app.dependency_overrides[get_current_tenant_user] = lambda: principal

    @app.post("/review")
    async def review(
        actor: TenantPrincipalSchema = Depends(
            require_permission(Module.REVIEW, PermissionAction.APPROVE)
        ),
    ) -> dict:
        return {"name": actor.name}

    @app.get("/overview")
    async def overview(
        actor: TenantPrincipalSchema = Depends(
            require_any_permission(
                (Module.PLAN, PermissionAction.READ),
                (Module.DASHBOARD, PermissionAction.READ),
            )
        ),
    ) -> dict:
        return {"name": actor.name}

    return TestClient(app)


class TestRequirePermissionGuard:
    @pytest.mark.unit
    def test_user_with_the_permission_passes(self):
        client = build_client(build_principal({"review": ["read", "approve"]}))

        response = client.post("/review")

        assert response.status_code == 200

    @pytest.mark.unit
    def test_user_without_the_action_is_forbidden(self):
        client = build_client(build_principal({"review": ["read"]}))

        response = client.post("/review")

        assert response.status_code == 403
        assert response.json() == {"error": "No tienes permiso para esta acción"}

    @pytest.mark.unit
    def test_any_of_the_permissions_is_enough(self):
        client = build_client(build_principal({"dashboard": ["read"]}))

        assert client.get("/overview").status_code == 200

    @pytest.mark.unit
    def test_none_of_the_permissions_is_forbidden(self):
        client = build_client(build_principal({"report": ["read"]}))

        assert client.get("/overview").status_code == 403
