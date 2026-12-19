import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.modules.health.routes.check_health_router import router


class TestCheckHealthRouter:
    @pytest.mark.unit
    def test_returns_ok(self):
        app = FastAPI()
        app.include_router(router)
        client = TestClient(app)

        response = client.get("/health")

        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
