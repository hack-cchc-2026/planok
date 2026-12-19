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
        "PUBLIC_BASE_URL": "http://localhost:3010",
        "STORAGE_BACKEND": "local",
        "STORAGE_LOCAL_DIR": "/tmp/probee-test-storage",
        "STORAGE_BUCKET": "",
        "STORAGE_ENDPOINT_URL": "",
        "AWS_REGION": "us-east-1",
        "ASSISTANT_PROVIDER": "disabled",
        "BEDROCK_MODEL_ID": "us.anthropic.claude-sonnet-4-6",
        "ASSISTANT_MAX_TOKENS": "2048",
        "MCP_ALLOWED_ORIGINS": "",
    }
)
