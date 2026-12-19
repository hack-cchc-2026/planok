import httpx
import pytest
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from src.core.database import get_session
from src.core.guards.get_current_tenant_user_guard import get_current_tenant_user
from src.core.guards.tests.role_headers_support import principal_from_role_headers
from src.main import create_app

REPORT_PATH = "/api/v1/report"


def build_app(session_factory: async_sessionmaker[AsyncSession]) -> FastAPI:
    app = create_app()

    async def override_session():
        async with session_factory() as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    app.dependency_overrides[get_current_tenant_user] = principal_from_role_headers
    return app


async def get_report(session_factory, headers: dict[str, str]) -> httpx.Response:
    transport = httpx.ASGITransport(app=build_app(session_factory))
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        return await client.get(REPORT_PATH, headers=headers)


class TestGetReportE2E:
    @pytest.mark.e2e
    @pytest.mark.parametrize("role", ["mandante", "revisor"])
    async def test_allowed_roles_get_the_t1_numbers(self, seeded_session_factory, role: str):
        response = await get_report(seeded_session_factory, {"X-Role": role, "X-Name": "Marta"})

        body = response.json()
        assert (
            response.status_code,
            body["plannedProgress"],
            body["actualProgress"],
            body["deviationPoints"],
            body["deviationDays"],
            body["generatedBy"],
        ) == (200, 59, 27, -32, 1.2, "Marta")

    @pytest.mark.e2e
    async def test_the_body_exposes_every_section_in_camel_case(self, seeded_session_factory):
        response = await get_report(seeded_session_factory, {"X-Role": "mandante", "X-Name": "Marta"})

        assert set(response.json()) == {
            "projectName",
            "simulatedToday",
            "generatedBy",
            "plannedProgress",
            "actualProgress",
            "deviationPoints",
            "deviationDays",
            "curve",
            "zones",
            "statusCounts",
            "lateWorkItems",
            "statusNotes",
            "findings",
            "backingEvidences",
        }

    @pytest.mark.e2e
    async def test_late_work_items_match_the_dashboard_endpoint(self, seeded_session_factory):
        headers = {"X-Role": "revisor", "X-Name": "Dani"}
        transport = httpx.ASGITransport(app=build_app(seeded_session_factory))
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            report = await client.get(REPORT_PATH, headers=headers)
            dashboard = await client.get("/api/v1/dashboard", headers=headers)

        assert report.json()["lateWorkItems"] == dashboard.json()["lateWorkItems"]

    @pytest.mark.e2e
    async def test_backing_evidence_lists_verified_work_items_newest_first(self, seeded_session_factory):
        response = await get_report(seeded_session_factory, {"X-Role": "mandante", "X-Name": "Marta"})

        backing = response.json()["backingEvidences"]
        assert [item["workItemId"] for item in backing] == ["P05", "P13", "P01"]
        assert all(item["reviewedBy"] and item["verifiedAt"] and item["photoUrl"] for item in backing)

    @pytest.mark.e2e
    async def test_the_auditor_gets_403(self, seeded_session_factory):
        response = await get_report(seeded_session_factory, {"X-Role": "auditor", "X-Name": "Nico"})

        assert response.status_code == 403

    @pytest.mark.e2e
    async def test_without_role_headers_it_gets_401(self, seeded_session_factory):
        response = await get_report(seeded_session_factory, {})

        assert response.status_code == 401
