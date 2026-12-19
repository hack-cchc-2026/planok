import os

os.environ.update(
    {
        "APP_NAME": "Probee Backend Test",
        "APP_VERSION": "0.0.0",
        "API_PREFIX": "/api/v1",
        "LOG_LEVEL": "INFO",
        "CORS_ORIGINS": "http://localhost:3010",
        "ENABLE_DEMO_RESET": "false",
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
    }
)
