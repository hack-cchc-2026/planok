from functools import lru_cache

from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str
    app_version: str
    api_prefix: str
    log_level: str
    cors_origins_raw: str = Field(alias="CORS_ORIGINS")
    enable_demo_reset: bool

    storage_endpoint_url: str
    storage_bucket: str
    storage_region: str
    storage_access_key: str
    storage_secret_key: str
    storage_timeout_seconds: int
    storage_max_retries: int
    max_photo_bytes: int
    photo_url_prefix: str

    db_user: str
    db_password: str
    db_name: str
    db_host: str
    db_port: int

    jwt_secret: str = Field(min_length=32)
    jwt_expires_minutes: int = Field(gt=0)

    # Primer administrador de plataforma. Se crea solo si no existe ninguno. Vacíos: no se crea.
    platform_admin_email: str
    platform_admin_password: str
    platform_admin_name: str

    # Contraseña de los usuarios de ejemplo de la organización demo. Vacía: no se crean.
    demo_user_password: str

    # URL pública (la del frontend, que reenvía /mcp, /oauth y /.well-known al backend).
    # Se usa como issuer de OAuth y para armar la URL del servidor MCP de cada organización.
    public_base_url: str

    # Archivos: "local" guarda en disco (storage_local_dir); "s3" usa el bucket con el rol de IAM.
    # storage_bucket, storage_endpoint_url y storage_region (arriba) se usan con "s3".
    storage_backend: str = Field(pattern="^(local|s3)$")
    storage_local_dir: str
    aws_region: str

    # Asistente: "bedrock" usa Amazon Bedrock (Converse) con el rol de IAM; "disabled" lo apaga.
    assistant_provider: str = Field(pattern="^(bedrock|disabled)$")
    bedrock_model_id: str
    assistant_max_tokens: int = Field(gt=0, le=8192)

    # Orígenes de navegador aceptados por el servidor MCP (además de public_base_url), separados por coma.
    mcp_allowed_origins_raw: str = Field(alias="MCP_ALLOWED_ORIGINS")
    # Geocodificador para ubicar la obra desde su dirección (Nominatim/OpenStreetMap). Vacío lo apaga.
    geocoder_url: str = "https://nominatim.openstreetmap.org"
    geocoder_user_agent: str = ""
    geocoder_country_codes: str = "cl"

    @computed_field
    @property
    def public_base(self) -> str:
        return self.public_base_url.rstrip("/")

    @computed_field
    @property
    def mcp_allowed_origins(self) -> list[str]:
        extra = [origin.strip() for origin in self.mcp_allowed_origins_raw.split(",") if origin.strip()]
        return [self.public_base, *extra]

    @computed_field
    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins_raw.split(",") if origin.strip()]

    @computed_field
    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
