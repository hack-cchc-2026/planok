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
