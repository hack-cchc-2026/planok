from urllib.parse import urlparse

from pydantic import Field, field_validator

from src.shared.constants.llm_constants import MAX_API_KEY_LENGTH, MAX_MODEL_LENGTH
from src.shared.enums.llm_provider_enum import LlmProvider
from src.shared.schemas.api_schema import ApiSchema


class LlmProviderOptionSchema(ApiSchema):
    provider: LlmProvider
    label: str
    default_model: str | None
    requires_api_key: bool


class TenantLlmSettingsSchema(ApiSchema):
    provider: LlmProvider
    model: str
    region: str
    base_url: str
    has_api_key: bool
    api_key_hint: str
    effective_model: str | None
    is_ready: bool
    options: list[LlmProviderOptionSchema]


class UpdateTenantLlmSettingsSchema(ApiSchema):
    provider: LlmProvider
    model: str = Field(default="", max_length=MAX_MODEL_LENGTH)
    region: str = Field(default="", max_length=30, pattern=r"^([a-z]{2}(-[a-z]+)+-\d)?$")
    base_url: str = Field(default="", max_length=300)
    # None: no cambia la clave guardada. "": la borra. Otro valor: la reemplaza.
    api_key: str | None = Field(default=None, max_length=MAX_API_KEY_LENGTH)

    @field_validator("model")
    @classmethod
    def check_model(cls, value: str) -> str:
        value = value.strip()
        if value and not all(char.isalnum() or char in "-._:/@" for char in value):
            raise ValueError("invalid model")
        return value

    @field_validator("base_url")
    @classmethod
    def check_base_url(cls, value: str) -> str:
        value = value.strip().rstrip("/")
        if value:
            parsed = urlparse(value)
            if parsed.scheme != "https" or not parsed.netloc:
                raise ValueError("base url must be https")
        return value


class TenantLlmTestResultSchema(ApiSchema):
    ok: bool
    message: str
