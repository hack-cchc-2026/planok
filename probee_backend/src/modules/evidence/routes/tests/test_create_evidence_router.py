import json
from datetime import datetime, timezone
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
from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.exceptions.forbidden_exception_handler import forbidden_exception_handler
from src.core.exceptions.request_validation_exception_handler import (
    request_validation_exception_handler,
)
from src.core.exceptions.unauthorized_exception import UnauthorizedException
from src.core.exceptions.unauthorized_exception_handler import unauthorized_exception_handler
from src.modules.evidence.routes.create_evidence_router import router
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.result_enum import Result
from src.shared.schemas.evidence_schema import EvidenceSchema

SERVICE_PATH = "src.modules.evidence.routes.create_evidence_router.CreateEvidenceService"
META = [{"hash": "aa", "lat": -33.4, "lon": -70.5, "capturedAt": "2026-12-18T10:00:00.000Z"}]


def build_client() -> TestClient:
    app = FastAPI()
    app.add_exception_handler(UnauthorizedException, unauthorized_exception_handler)
    app.add_exception_handler(ForbiddenException, forbidden_exception_handler)
    app.add_exception_handler(BadRequestException, bad_request_exception_handler)
    app.add_exception_handler(RequestValidationError, request_validation_exception_handler)
    app.dependency_overrides[get_session] = lambda: MagicMock()
    app.dependency_overrides[get_current_tenant_user] = principal_from_role_headers
    app.state.storage_client = MagicMock()
    app.include_router(router)

    return TestClient(app)


def build_evidence() -> EvidenceSchema:
    return EvidenceSchema(
        id="E-1",
        work_item_id="P04",
        auditor="Nico",
        photos=[],
        result=Result.COMPLIES,
        criteria_met=[],
        comment="",
        flags=[],
        status=EvidenceStatus.PENDING,
        registered_at=datetime(2026, 12, 18, tzinfo=timezone.utc),
    )


def build_form(**overrides) -> dict:
    form = {"workItemId": "P04", "result": "cumple", "criteriaMet": "[]", "comment": "", "photosMeta": json.dumps(META)}
    form.update(overrides)

    return form


FILES = [("photos", ("a.jpg", b"bytes", "image/jpeg"))]
AUDITOR = {"X-Role": "auditor", "X-Name": "Nico"}


class TestCreateEvidenceRouter:
    @pytest.mark.unit
    def test_an_auditor_creates_an_evidence(self):
        service_class = MagicMock()
        service_class.return_value.execute = AsyncMock(return_value=build_evidence())

        with patch(SERVICE_PATH, service_class):
            response = build_client().post("/projects/auditorium/evidences", data=build_form(), files=FILES, headers=AUDITOR)

        assert response.status_code == 201
        assert response.json()["status"] == "pendiente"
        actor, project_id, upload = service_class.return_value.execute.await_args.args
        assert (actor.name, project_id) == ("Nico", "auditorium")
        assert upload.photos[0].content == b"bytes"
        assert upload.photos[0].meta.hash == "aa"

    @pytest.mark.unit
    @pytest.mark.parametrize("role", ["revisor", "mandante"])
    def test_other_roles_are_forbidden(self, role: str):
        response = build_client().post(
            "/evidences",
            data=build_form(),
            files=FILES,
            headers={"X-Role": role, "X-Name": "Dani"},
        )

        assert response.status_code == 403

    @pytest.mark.unit
    def test_without_role_headers_it_is_unauthorized(self):
        response = build_client().post("/projects/auditorium/evidences", data=build_form(), files=FILES)

        assert response.status_code == 401

    @pytest.mark.unit
    def test_missing_photos_is_a_bad_request_naming_the_field(self):
        response = build_client().post("/projects/auditorium/evidences", data=build_form(), headers=AUDITOR)

        assert response.status_code == 400
        assert response.json()["field"] == "photos"

    @pytest.mark.unit
    def test_an_unknown_result_is_a_bad_request(self):
        response = build_client().post("/projects/auditorium/evidences", data=build_form(result="quizas"), files=FILES, headers=AUDITOR)

        assert response.status_code == 400
        assert response.json()["field"] == "result"

    @pytest.mark.unit
    def test_a_long_comment_is_a_bad_request(self):
        response = build_client().post("/projects/auditorium/evidences", data=build_form(comment="x" * 201), files=FILES, headers=AUDITOR)

        assert response.status_code == 400
        assert response.json()["field"] == "comment"

    @pytest.mark.unit
    def test_metadata_must_match_the_number_of_photos(self):
        two_files = [*FILES, ("photos", ("b.jpg", b"more", "image/jpeg"))]

        response = build_client().post("/projects/auditorium/evidences", data=build_form(), files=two_files, headers=AUDITOR)

        assert response.status_code == 400
        assert response.json()["field"] == "photosMeta"

    @pytest.mark.unit
    def test_invalid_metadata_is_a_bad_request(self):
        response = build_client().post("/projects/auditorium/evidences", data=build_form(photosMeta="no"), files=FILES, headers=AUDITOR)

        assert response.status_code == 400
        assert response.json()["field"] == "photosMeta"
