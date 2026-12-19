import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from src.core.exceptions.unauthorized_exception import UnauthorizedException
from src.core.exceptions.unauthorized_exception_handler import (
    unauthorized_exception_handler,
)
from src.core.guards.get_current_actor_guard import get_current_actor
from src.shared.schemas.actor_schema import ActorSchema


def build_client() -> TestClient:
    app = FastAPI()
    app.add_exception_handler(UnauthorizedException, unauthorized_exception_handler)

    @app.get("/me")
    async def read_actor(actor: ActorSchema = Depends(get_current_actor)) -> dict:
        return {"role": actor.role.value, "name": actor.name}

    return TestClient(app)


class TestGetCurrentActorGuard:
    @pytest.mark.unit
    def test_valid_headers_return_the_actor(self):
        client = build_client()

        response = client.get("/me", headers={"X-Role": "revisor", "X-Name": " Dani "})

        assert response.status_code == 200
        assert response.json() == {"role": "revisor", "name": "Dani"}

    @pytest.mark.unit
    def test_missing_role_is_unauthorized(self):
        client = build_client()

        response = client.get("/me", headers={"X-Name": "Dani"})

        assert response.status_code == 401
        assert response.json() == {"error": "Elige un rol para continuar"}

    @pytest.mark.unit
    def test_unknown_role_is_unauthorized(self):
        client = build_client()

        response = client.get("/me", headers={"X-Role": "jefe", "X-Name": "Dani"})

        assert response.status_code == 401

    @pytest.mark.unit
    @pytest.mark.parametrize("name", ["", "   ", "x" * 41])
    def test_blank_or_too_long_name_is_unauthorized(self, name: str):
        client = build_client()

        response = client.get("/me", headers={"X-Role": "auditor", "X-Name": name})

        assert response.status_code == 401
        assert response.json() == {"error": "Escribe tu nombre para continuar"}
