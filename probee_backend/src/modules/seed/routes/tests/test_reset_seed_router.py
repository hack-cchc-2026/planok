from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

from src.core.config import settings
from src.core.database import get_session
from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.exceptions.forbidden_exception_handler import forbidden_exception_handler
from src.core.exceptions.not_found_exception import NotFoundException
from src.core.exceptions.not_found_exception_handler import not_found_exception_handler
from src.core.guards.get_current_tenant_user_guard import get_current_tenant_user
from src.core.middlewares.activity_log_middleware import ActivityLogMiddleware
from src.modules.seed.routes.reset_seed_router import router
from src.shared.constants.tenant_constants import DEMO_TENANT_ID
from src.shared.enums.activity_status_enum import ActivityStatus
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

LOAD_SEED_SERVICE_PATH = "src.modules.seed.routes.reset_seed_router.LoadSeedService"
RECORD_ACTIVITY_PATH = "src.core.middlewares.activity_log_middleware.record_activity"

APPROVER_PERMISSIONS = {"plan": ["read", "write", "approve"], "review": ["read", "approve"]}
NON_APPROVER_PERMISSIONS = {"plan": ["read", "write"], "review": ["read", "approve"]}


def build_principal(permissions: dict[str, list[str]]) -> TenantPrincipalSchema:
    return TenantPrincipalSchema(
        user_id="user-1",
        tenant_id=DEMO_TENANT_ID,
        tenant_slug="demo",
        tenant_name="Demo",
        name="Ana Admin",
        email="admin@demo.probee.cl",
        enabled_modules=list(permissions),
        permissions=permissions,
    )


def build_client(permissions: dict[str, list[str]]) -> TestClient:
    principal = build_principal(permissions)

    async def current_tenant_user(request: Request) -> TenantPrincipalSchema:
        request.state.tenant_principal = principal
        return principal

    app = FastAPI()
    app.add_middleware(ActivityLogMiddleware)
    app.add_exception_handler(ForbiddenException, forbidden_exception_handler)
    app.add_exception_handler(NotFoundException, not_found_exception_handler)
    app.dependency_overrides[get_session] = lambda: MagicMock()
    app.dependency_overrides[get_current_tenant_user] = current_tenant_user
    app.include_router(router)
    return TestClient(app)


def build_load_seed_service_class() -> MagicMock:
    service_class = MagicMock()
    service_class.return_value.execute = AsyncMock()
    return service_class


class TestResetSeedRouter:
    @pytest.mark.unit
    def test_without_plan_approve_it_is_forbidden_and_logged_as_denied(self, monkeypatch):
        monkeypatch.setattr(settings, "enable_demo_reset", True)
        service_class = build_load_seed_service_class()
        record_activity = AsyncMock()

        with patch(LOAD_SEED_SERVICE_PATH, service_class), patch(RECORD_ACTIVITY_PATH, record_activity):
            response = build_client(NON_APPROVER_PERMISSIONS).post("/seed/reset")

        entry = record_activity.await_args.args[0]
        assert (response.status_code, service_class.return_value.execute.await_count) == (403, 0)
        assert entry.status == ActivityStatus.DENIED

    @pytest.mark.unit
    def test_with_plan_approve_and_the_flag_on_it_resets_and_logs_the_action(self, monkeypatch):
        monkeypatch.setattr(settings, "enable_demo_reset", True)
        service_class = build_load_seed_service_class()
        record_activity = AsyncMock()

        with patch(LOAD_SEED_SERVICE_PATH, service_class), patch(RECORD_ACTIVITY_PATH, record_activity):
            response = build_client(APPROVER_PERMISSIONS).post("/seed/reset")

        entry = record_activity.await_args.args[0]
        assert response.status_code == 204
        service_class.return_value.execute.assert_awaited_once_with(DEMO_TENANT_ID)
        assert (entry.summary, entry.module, entry.status, entry.user_name) == (
            "Restableció los datos de ejemplo",
            "plan",
            ActivityStatus.SUCCESS,
            "Ana Admin",
        )

    @pytest.mark.unit
    @pytest.mark.parametrize("permissions", [APPROVER_PERMISSIONS, NON_APPROVER_PERMISSIONS])
    def test_with_the_flag_off_it_returns_404_without_resetting(self, monkeypatch, permissions):
        monkeypatch.setattr(settings, "enable_demo_reset", False)
        service_class = build_load_seed_service_class()

        with patch(LOAD_SEED_SERVICE_PATH, service_class), patch(RECORD_ACTIVITY_PATH, AsyncMock()):
            response = build_client(permissions).post("/seed/reset")

        assert (response.status_code, service_class.return_value.execute.await_count) == (404, 0)
