import os

os.environ.update(
    {
        "APP_NAME": "Probee Backend Test",
        "APP_VERSION": "0.0.0",
        "API_PREFIX": "/api/v1",
        "LOG_LEVEL": "INFO",
        "CORS_ORIGINS": "http://localhost:3010",
        "ENABLE_DEMO_RESET": "false",
        "STORAGE_ENDPOINT_URL": "http://localhost:4566",
        "STORAGE_BUCKET": "probee-test",
        "STORAGE_REGION": "us-east-1",
        "STORAGE_ACCESS_KEY": "test",
        "STORAGE_SECRET_KEY": "test",
        "STORAGE_TIMEOUT_SECONDS": "5",
        "STORAGE_MAX_RETRIES": "1",
        "MAX_PHOTO_BYTES": "5242880",
        "PHOTO_URL_PREFIX": "/api/photos",
        "DB_USER": "postgres",
        "DB_PASSWORD": "postgres",
        "DB_NAME": "probee_test",
        "DB_HOST": "localhost",
        "DB_PORT": "5432",
        "JWT_SECRET": "test-secret-with-at-least-thirty-two-characters",
        "JWT_EXPIRES_MINUTES": "60",
        "PLATFORM_ADMIN_EMAIL": "",
        "PLATFORM_ADMIN_PASSWORD": "",
        "PLATFORM_ADMIN_NAME": "",
        "DEMO_USER_PASSWORD": "",
        "PUBLIC_BASE_URL": "http://localhost:3010",
        "STORAGE_BACKEND": "local",
        "STORAGE_LOCAL_DIR": "/tmp/probee-test-storage",
        "AWS_REGION": "us-east-1",
        "ASSISTANT_PROVIDER": "disabled",
        "BEDROCK_MODEL_ID": "us.anthropic.claude-sonnet-4-6",
        "ASSISTANT_MAX_TOKENS": "2048",
        "MCP_ALLOWED_ORIGINS": "",
        # Las pruebas no consultan el geocodificador real.
        "GEOCODER_URL": "",
    }
)

# Como en la aplicación: todos los modelos registrados, para que SQLAlchemy resuelva sus relaciones.
import src.core.model_registry  # noqa: E402, F401

import pytest  # noqa: E402

from src.core.clients.geocoding_client import GeocodedAddress, set_geocoding_client  # noqa: E402

# Punto fijo donde el geocodificador de prueba ubica cualquier dirección (Santiago centro).
TEST_GEOCODED_LAT = -33.4489
TEST_GEOCODED_LON = -70.6693


class OfflineGeocoder:
    """Geocodificador de prueba, sin red: ubica cualquier dirección en un punto fijo, salvo las que dicen «no existe»."""

    async def geocode(self, address: str) -> GeocodedAddress | None:
        if "no existe" in address.lower():
            return None
        return GeocodedAddress(lat=TEST_GEOCODED_LAT, lon=TEST_GEOCODED_LON, label=f"{address}, Chile")


@pytest.fixture(autouse=True)
def offline_geocoder():
    set_geocoding_client(OfflineGeocoder())
    yield
    set_geocoding_client(None)
