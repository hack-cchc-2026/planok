from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.testclient import TestClient

from src.core.database import get_session
from src.core.guards.get_current_tenant_user_guard import get_current_tenant_user
from src.core.guards.tests.role_headers_support import principal_from_role_headers
from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.bad_request_exception_handler import bad_request_exception_handler
from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.conflict_exception_handler import conflict_exception_handler
from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.exceptions.forbidden_exception_handler import forbidden_exception_handler
from src.core.exceptions.not_found_exception import NotFoundException
from src.core.exceptions.not_found_exception_handler import not_found_exception_handler
from src.core.exceptions.request_validation_exception_handler import (
    request_validation_exception_handler,
)
from src.core.exceptions.unauthorized_exception import UnauthorizedException
from src.core.exceptions.unauthorized_exception_handler import unauthorized_exception_handler
from src.modules.evidence.routes.review_evidence_router import router
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.result_enum import Result
from src.shared.schemas.evidence_schema import EvidenceSchema

SERVICE_PATH = "src.modules.evidence.routes.review_evidence_router.ReviewEvidenceService"
DEFAULT_PROJECT_PATH = "src.modules.evidence.routes.review_evidence_router.ResolveDefaultProjectService"
REVIEWER = {"X-Role": "revisor", "X-Name": "Dani"}


def build_client() -> TestClient:
    app = FastAPI()
    app.add_exception_handler(UnauthorizedException, unauthorized_exception_handler)
    app.add_exception_handler(ForbiddenException, forbidden_exception_handler)
    app.add_exception_handler(NotFoundException, not_found_exception_handler)
    app.add_exception_handler(ConflictException, conflict_exception_handler)
    app.add_exception_handler(BadRequestException, bad_request_exception_handler)
    app.add_exception_handler(RequestValidationError, request_validation_exception_handler)
    app.dependency_overrides[get_session] = lambda: MagicMock()
    app.dependency_overrides[get_current_tenant_user] = principal_from_role_headers
    app.include_router(router)

    return TestClient(app)


def build_service_class(result=None, error: Exception | None = None) -> MagicMock:
    service_class = MagicMock()
    if error is not None:
        service_class.return_value.execute = AsyncMock(side_effect=error)
    else:
        service_class.return_value.execute = AsyncMock(return_value=result)

    return service_class


def build_evidence() -> EvidenceSchema:
    return EvidenceSchema(
        id="E5",
        work_item_id="P07",
        auditor="Nico",
        photos=[],
        result=Result.COMPLIES,
        criteria_met=[],
        comment="",
        flags=[],
        status=EvidenceStatus.VERIFIED,
        registered_at=datetime(2026, 12, 18, tzinfo=timezone.utc),
        reviewed_by="Dani",
        reviewed_at=datetime(2026, 12, 18, 10, tzinfo=timezone.utc),
    )


class TestReviewEvidenceRouter:
    @pytest.mark.unit
    def test_a_reviewer_gets_the_reviewed_evidence(self):
        service_class = build_service_class(build_evidence())

        with patch(SERVICE_PATH, service_class):
            response = build_client().patch("/projects/auditorium/evidences/E5", json={"status": "verificada"}, headers=REVIEWER)

        assert (response.status_code, response.json()["reviewedBy"]) == (200, "Dani")

    @pytest.mark.unit
    def test_the_service_receives_the_id_the_actor_and_the_body(self):
        service_class = build_service_class(build_evidence())

        with patch(SERVICE_PATH, service_class):
            build_client().patch(
                "/projects/auditorium/evidences/E5",
                json={"status": "rechazada", "rejectionReason": "Borrosa"},
                headers=REVIEWER,
            )

        project_id, evidence_id, actor, review = service_class.return_value.execute.await_args.args
        assert (project_id, evidence_id, actor.name, review.rejection_reason) == (
            "auditorium",
            "E5",
            "Dani",
            "Borrosa",
        )

    @pytest.mark.unit
    def test_the_deprecated_route_reviews_in_the_first_active_project(self):
        service_class = build_service_class(build_evidence())
        default_project_service = MagicMock()
        default_project_service.return_value.execute = AsyncMock(return_value=SimpleNamespace(id="auditorium"))

        with patch(SERVICE_PATH, service_class), patch(DEFAULT_PROJECT_PATH, default_project_service):
            response = build_client().patch("/evidences/E5", json={"status": "verificada"}, headers=REVIEWER)

        assert response.status_code == 200
        assert service_class.return_value.execute.await_args.args[:2] == ("auditorium", "E5")

    @pytest.mark.unit
    @pytest.mark.parametrize("role", ["auditor", "mandante"])
    def test_other_roles_are_forbidden(self, role: str):
        response = build_client().patch(
            "/projects/auditorium/evidences/E5",
            json={"status": "verificada"},
            headers={"X-Role": role, "X-Name": "Nico"},
        )

        assert response.status_code == 403

    @pytest.mark.unit
    def test_without_role_headers_it_is_unauthorized(self):
        response = build_client().patch("/projects/auditorium/evidences/E5", json={"status": "verificada"})

        assert response.status_code == 401

    @pytest.mark.unit
    def test_an_invalid_status_is_a_bad_request_naming_the_field(self):
        response = build_client().patch("/projects/auditorium/evidences/E5", json={"status": "quizas"}, headers=REVIEWER)

        assert (response.status_code, response.json()["field"]) == (400, "status")

    @pytest.mark.unit
    def test_a_rejection_without_reason_is_a_bad_request_naming_the_field(self):
        error = BadRequestException("Escribe el motivo del rechazo", "rejectionReason")

        with patch(SERVICE_PATH, build_service_class(error=error)):
            response = build_client().patch("/projects/auditorium/evidences/E5", json={"status": "rechazada"}, headers=REVIEWER)

        assert (response.status_code, response.json()["field"]) == (400, "rejectionReason")

    @pytest.mark.unit
    def test_an_unknown_evidence_is_not_found(self):
        error = NotFoundException("No se encontró la evidencia")

        with patch(SERVICE_PATH, build_service_class(error=error)):
            response = build_client().patch("/projects/auditorium/evidences/X", json={"status": "verificada"}, headers=REVIEWER)

        assert response.status_code == 404

    @pytest.mark.unit
    def test_the_current_status_is_a_conflict_with_a_message(self):
        with patch(SERVICE_PATH, build_service_class(error=ConflictException("Ya está verificada"))):
            response = build_client().patch("/projects/auditorium/evidences/E5", json={"status": "verificada"}, headers=REVIEWER)

        assert (response.status_code, response.json()["error"]) == (409, "Ya está verificada")
