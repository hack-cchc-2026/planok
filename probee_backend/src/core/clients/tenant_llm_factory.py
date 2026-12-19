from src.core.clients.llm_client import (
    BedrockLlmClient,
    DisabledLlmClient,
    LlmClient,
    get_llm_client,
)
from src.core.clients.llm_providers import (
    AnthropicLlmClient,
    BedrockApiKeyLlmClient,
    GeminiLlmClient,
    OpenAiLlmClient,
)
from src.core.config import settings
from src.modules.tenant.models.tenant_model import Tenant
from src.shared.constants.llm_constants import API_KEY_REQUIRED, DEFAULT_MODELS
from src.shared.enums.llm_provider_enum import LlmProvider
from src.shared.helpers.auth.secret_box_helper import decrypt_secret

_overrides: dict[str, LlmClient] = {}


def describe_tenant_llm(tenant: Tenant | None) -> tuple[LlmProvider, str | None]:
    """Proveedor efectivo y modelo, sin abrir la clave."""
    provider = LlmProvider(tenant.llm_provider) if tenant and tenant.llm_provider else LlmProvider.PLATFORM
    if provider == LlmProvider.PLATFORM:
        if settings.assistant_provider == "disabled":
            return provider, None
        return provider, settings.bedrock_model_id
    return provider, tenant.llm_model or DEFAULT_MODELS[provider]


def is_tenant_llm_ready(tenant: Tenant | None) -> bool:
    provider, model = describe_tenant_llm(tenant)
    if model is None:
        return False
    if provider in API_KEY_REQUIRED:
        return bool(tenant and tenant.llm_api_key_encrypted)
    return True


def get_llm_client_for_tenant(tenant: Tenant | None) -> LlmClient:
    if tenant is not None and tenant.id in _overrides:
        return _overrides[tenant.id]

    provider, model = describe_tenant_llm(tenant)
    if provider == LlmProvider.PLATFORM or tenant is None:
        return get_llm_client()
    if model is None:
        return DisabledLlmClient()

    api_key = decrypt_secret(settings.jwt_secret, tenant.llm_api_key_encrypted) if tenant.llm_api_key_encrypted else None
    base_url = tenant.llm_base_url or None
    if provider in API_KEY_REQUIRED and not api_key:
        return DisabledLlmClient()

    if provider == LlmProvider.BEDROCK:
        region = tenant.llm_region or settings.aws_region
        if api_key:
            return BedrockApiKeyLlmClient(api_key, model, region)
        return BedrockLlmClient(model, region)
    if provider == LlmProvider.ANTHROPIC:
        return AnthropicLlmClient(api_key or "", model, base_url)
    if provider == LlmProvider.OPENAI:
        return OpenAiLlmClient(api_key or "", model, base_url)
    return GeminiLlmClient(api_key or "", model, base_url)


def set_tenant_llm_override(tenant_id: str, client: LlmClient | None) -> None:
    """Permite reemplazar el modelo de una organización en pruebas."""
    if client is None:
        _overrides.pop(tenant_id, None)
    else:
        _overrides[tenant_id] = client
