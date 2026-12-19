import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.exceptions.forbidden_exception_handler import forbidden_exception_handler
from src.core.exceptions.unauthorized_exception import UnauthorizedException
from src.core.exceptions.unauthorized_exception_handler import (
    unauthorized_exception_handler,
)
from src.core.guards.require_roles_guard import require_roles
from src.shared.enums.role_enum import Role
from src.shared.schemas.actor_schema import ActorSchema


def build_client() -> TestClient:
    app = FastAPI()
    app.add_exception_handler(UnauthorizedException, unauthorized_exception_handler)
    app.add_exception_handler(ForbiddenException, forbidden_exception_handler)

    @app.post("/review")
    async def review(
        actor: ActorSchema = Depends(require_roles(Role.REVIEWER)),
    ) -> dict:
        return {"name": actor.name}

    return TestClient(app)


class TestRequireRolesGuard:
    @pytest.mark.unit
    def test_allowed_role_passes(self):
        client = build_client()

        response = client.post("/review", headers={"X-Role": "revisor", "X-Name": "Dani"})

        assert response.status_code == 200

    @pytest.mark.unit
    @pytest.mark.parametrize("role", ["auditor", "mandante"])
    def test_other_roles_are_forbidden(self, role: str):
        client = build_client()

        response = client.post("/review", headers={"X-Role": role, "X-Name": "Nico"})

        assert response.status_code == 403
        assert response.json() == {"error": "No tienes permiso para esta acción"}

    @pytest.mark.unit
    def test_missing_headers_are_unauthorized(self):
        client = build_client()

        response = client.post("/review")

        assert response.status_code == 401
