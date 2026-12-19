from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.core.exceptions.not_found_exception import NotFoundException
from src.core.exceptions.not_found_exception_handler import not_found_exception_handler
from src.modules.evidence.routes.read_photo_router import router

SERVICE_PATH = "src.modules.evidence.routes.read_photo_router.ReadPhotoService"
VALID_KEY = "a" * 32 + ".jpg"


def build_client() -> TestClient:
    app = FastAPI()
    app.add_exception_handler(NotFoundException, not_found_exception_handler)
    app.state.storage_client = MagicMock()
    app.include_router(router)

    return TestClient(app)


class TestReadPhotoRouter:
    @pytest.mark.unit
    def test_returns_the_image_with_a_long_cache_without_requiring_a_role(self):
        service_class = MagicMock()
        service_class.return_value.execute = AsyncMock(return_value=(b"image-bytes", "image/jpeg"))

        with patch(SERVICE_PATH, service_class):
            response = build_client().get(f"/photos/{VALID_KEY}")

        assert response.status_code == 200
        assert response.content == b"image-bytes"
        assert response.headers["content-type"] == "image/jpeg"
        assert "immutable" in response.headers["cache-control"]

    @pytest.mark.unit
    def test_a_missing_photo_is_not_found(self):
        service_class = MagicMock()
        service_class.return_value.execute = AsyncMock(side_effect=NotFoundException("No se encontró la foto"))

        with patch(SERVICE_PATH, service_class):
            response = build_client().get(f"/photos/{VALID_KEY}")

        assert response.status_code == 404

    @pytest.mark.unit
    @pytest.mark.parametrize("key", ["secret.txt", "abc.jpg", "A" * 32 + ".jpg", "a" * 32 + ".svg"])
    def test_a_malformed_key_never_reaches_the_storage(self, key: str):
        service_class = MagicMock()

        with patch(SERVICE_PATH, service_class):
            response = build_client().get(f"/photos/{key}")

        assert response.status_code == 404
        service_class.assert_not_called()
