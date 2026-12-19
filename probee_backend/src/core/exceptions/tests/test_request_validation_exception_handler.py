import pytest
from fastapi import FastAPI, Query
from fastapi.exceptions import RequestValidationError
from fastapi.testclient import TestClient

from src.core.exceptions.request_validation_exception_handler import (
    request_validation_exception_handler,
)


class TestRequestValidationExceptionHandler:
    @pytest.mark.unit
    def test_invalid_value_returns_400_with_field_and_spanish_message(self):
        app = FastAPI()
        app.add_exception_handler(RequestValidationError, request_validation_exception_handler)

        @app.get("/count")
        async def read_count(amount: int = Query(...)) -> dict:
            return {"amount": amount}

        response = TestClient(app).get("/count?amount=abc")

        assert response.status_code == 400
        assert response.json() == {
            "error": "El valor de «amount» no es válido",
            "field": "amount",
        }
