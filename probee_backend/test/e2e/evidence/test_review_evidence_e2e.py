import httpx
import pytest
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.core.database import get_session
from src.core.guards.get_current_tenant_user_guard import get_current_tenant_user
from src.core.guards.tests.role_headers_support import principal_from_role_headers
from src.main import create_app

REVIEWER = {"X-Role": "revisor", "X-Name": "Dani"}
EVIDENCE_PATH = "/api/v1/evidences/E5"


def build_app(session_factory: async_sessionmaker[AsyncSession]) -> FastAPI:
    app = create_app()

    async def override_session():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    app.dependency_overrides[get_current_tenant_user] = principal_from_role_headers

    return app


async def request(session_factory, method: str, path: str, **kwargs) -> httpx.Response:
    transport = httpx.ASGITransport(app=build_app(session_factory))
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        return await client.request(method, path, **kwargs)


class TestReviewEvidenceE2E:
    @pytest.mark.e2e
    async def test_verifying_returns_200_and_the_dashboard_marks_the_work_item_completed(self, seeded_session_factory):
        response = await request(
            seeded_session_factory, "PATCH", EVIDENCE_PATH, json={"status": "verificada"}, headers=REVIEWER
        )
        dashboard = await request(seeded_session_factory, "GET", "/api/v1/dashboard", headers=REVIEWER)

        assert (response.status_code, response.json()["reviewedBy"], dashboard.json()["statuses"]["P07"]) == (
            200,
            "Dani",
            "cumplida",
        )

    @pytest.mark.e2e
    async def test_rejecting_without_reason_returns_400_with_the_field(self, seeded_session_factory):
        response = await request(
            seeded_session_factory, "PATCH", EVIDENCE_PATH, json={"status": "rechazada"}, headers=REVIEWER
        )

        assert (response.status_code, response.json()["field"]) == (400, "rejectionReason")

    @pytest.mark.e2e
    async def test_rejecting_with_reason_returns_the_reason(self, seeded_session_factory):
        response = await request(
            seeded_session_factory,
            "PATCH",
            EVIDENCE_PATH,
            json={"status": "rechazada", "rejectionReason": "Foto borrosa"},
            headers=REVIEWER,
        )

        assert (response.status_code, response.json()["rejectionReason"]) == (200, "Foto borrosa")

    @pytest.mark.e2e
    async def test_requesting_the_current_status_returns_409(self, seeded_session_factory):
        response = await request(
            seeded_session_factory, "PATCH", EVIDENCE_PATH, json={"status": "pendiente"}, headers=REVIEWER
        )

        assert response.status_code == 409

    @pytest.mark.e2e
    async def test_an_unknown_evidence_returns_404(self, seeded_session_factory):
        response = await request(
            seeded_session_factory, "PATCH", "/api/v1/evidences/E-none", json={"status": "verificada"}, headers=REVIEWER
        )

        assert response.status_code == 404

    @pytest.mark.e2e
    async def test_an_invalid_status_returns_400(self, seeded_session_factory):
        response = await request(
            seeded_session_factory, "PATCH", EVIDENCE_PATH, json={"status": "quizas"}, headers=REVIEWER
        )

        assert response.status_code == 400

    @pytest.mark.e2e
    @pytest.mark.parametrize("role", ["auditor", "mandante"])
    async def test_other_roles_get_403(self, seeded_session_factory, role):
        response = await request(
            seeded_session_factory,
            "PATCH",
            EVIDENCE_PATH,
            json={"status": "verificada"},
            headers={"X-Role": role, "X-Name": "Nico"},
        )

        assert response.status_code == 403

    @pytest.mark.e2e
    async def test_without_headers_it_returns_401(self, seeded_session_factory):
        response = await request(seeded_session_factory, "PATCH", EVIDENCE_PATH, json={"status": "verificada"})

        assert response.status_code == 401
