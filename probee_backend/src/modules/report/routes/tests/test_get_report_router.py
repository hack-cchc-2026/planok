from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.core.database import get_session
from src.shared.constants.tenant_constants import DEMO_TENANT_ID
from src.core.guards.get_current_tenant_user_guard import get_current_tenant_user
from src.core.guards.tests.role_headers_support import principal_from_role_headers
from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.exceptions.forbidden_exception_handler import forbidden_exception_handler
from src.core.exceptions.not_found_exception import NotFoundException
from src.core.exceptions.not_found_exception_handler import not_found_exception_handler
from src.core.exceptions.unauthorized_exception import UnauthorizedException
from src.core.exceptions.unauthorized_exception_handler import unauthorized_exception_handler
from src.modules.report.routes.get_report_router import router
from src.shared.schemas.report_schema import ReportSchema

SERVICE_PATH = "src.modules.report.routes.get_report_router.GetReportService"
DEFAULT_PROJECT_PATH = "src.modules.report.routes.get_report_router.ResolveDefaultProjectService"


def build_client() -> TestClient:
    app = FastAPI()
    app.add_exception_handler(UnauthorizedException, unauthorized_exception_handler)
    app.add_exception_handler(ForbiddenException, forbidden_exception_handler)
    app.add_exception_handler(NotFoundException, not_found_exception_handler)
    app.dependency_overrides[get_session] = lambda: MagicMock()
    app.dependency_overrides[get_current_tenant_user] = principal_from_role_headers
    app.include_router(router)
    return TestClient(app)


def build_report() -> ReportSchema:
    return ReportSchema(
        project_name="Obra",
        today="2026-12-18",
        generated_by="Marta",
        planned_progress=59,
        actual_progress=27,
        deviation_points=-32,
        deviation_days=1.2,
        curve=[],
        zones=[],
        status_counts={},
        late_work_items=[],
        status_notes={},
        findings=[],
        backing_evidences=[],
    )


def build_service_class(error: Exception | None = None) -> MagicMock:
    service_class = MagicMock()
    if error is not None:
        service_class.return_value.execute = AsyncMock(side_effect=error)
    else:
        service_class.return_value.execute = AsyncMock(return_value=build_report())
    return service_class


class TestGetReportRouter:
    @pytest.mark.unit
    @pytest.mark.parametrize("role", ["mandante", "revisor"])
    def test_client_and_reviewer_get_the_report_in_camel_case(self, role: str):
        with patch(SERVICE_PATH, build_service_class()):
            response = build_client().get("/projects/auditorium/report", headers={"X-Role": role, "X-Name": "Marta"})

        body = response.json()
        assert (response.status_code, body["generatedBy"], body["deviationPoints"]) == (200, "Marta", -32)

    @pytest.mark.unit
    def test_the_service_receives_the_name_of_the_actor(self):
        service_class = build_service_class()
        with patch(SERVICE_PATH, service_class):
            build_client().get("/projects/auditorium/report", headers={"X-Role": "mandante", "X-Name": "Marta"})

        service_class.return_value.execute.assert_awaited_once_with(DEMO_TENANT_ID, "auditorium", "Marta")

    @pytest.mark.unit
    def test_the_deprecated_route_uses_the_first_active_project(self):
        service_class = build_service_class()
        default_project_service = MagicMock()
        default_project_service.return_value.execute = AsyncMock(return_value=SimpleNamespace(id="auditorium"))

        with patch(SERVICE_PATH, service_class), patch(DEFAULT_PROJECT_PATH, default_project_service):
            response = build_client().get("/report", headers={"X-Role": "mandante", "X-Name": "Marta"})

        assert response.status_code == 200
        service_class.return_value.execute.assert_awaited_once_with(DEMO_TENANT_ID, "auditorium", "Marta")

    @pytest.mark.unit
    def test_the_deprecated_route_is_404_without_an_active_project(self):
        default_project_service = MagicMock()
        default_project_service.return_value.execute = AsyncMock(side_effect=NotFoundException("No hay un proyecto activo"))

        with patch(SERVICE_PATH, build_service_class()), patch(DEFAULT_PROJECT_PATH, default_project_service):
            response = build_client().get("/report", headers={"X-Role": "mandante", "X-Name": "Marta"})

        assert response.status_code == 404

    @pytest.mark.unit
    def test_the_auditor_is_forbidden(self):
        service_class = build_service_class()
        with patch(SERVICE_PATH, service_class):
            response = build_client().get("/projects/auditorium/report", headers={"X-Role": "auditor", "X-Name": "Nico"})

        assert (response.status_code, service_class.return_value.execute.await_count) == (403, 0)

    @pytest.mark.unit
    def test_without_role_headers_it_is_unauthorized(self):
        with patch(SERVICE_PATH, build_service_class()):
            response = build_client().get("/projects/auditorium/report")

        assert response.status_code == 401

    @pytest.mark.unit
    def test_a_missing_project_returns_404(self):
        with patch(SERVICE_PATH, build_service_class(NotFoundException("No hay un proyecto cargado"))):
            response = build_client().get("/projects/auditorium/report", headers={"X-Role": "mandante", "X-Name": "Marta"})

        assert response.status_code == 404
