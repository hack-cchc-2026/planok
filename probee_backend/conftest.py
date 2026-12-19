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
    }
)
