from src.core.clients.llm_client import LlmUnavailableError
from src.core.clients.llm_models import fallback_models, list_provider_models
from src.core.clients.tenant_llm_factory import (
    describe_tenant_llm,
    get_llm_client_for_tenant,
    is_tenant_llm_ready,
)
from src.core.config import settings
from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.tenant.models.tenant_model import Tenant
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.modules.tenant.repositories.save_tenant_repository import SaveTenantRepository
from src.modules.tenant.services.get_tenant_service import TENANT_NOT_FOUND_MESSAGE
from src.shared.constants.llm_constants import API_KEY_REQUIRED, DEFAULT_MODELS, PROVIDER_LABELS
from src.shared.enums.llm_provider_enum import LlmProvider
from src.shared.helpers.auth.secret_box_helper import decrypt_secret, encrypt_secret
from src.shared.schemas.tenant_llm_schemas import (
    ListTenantLlmModelsSchema,
    LlmModelOptionSchema,
    LlmProviderOptionSchema,
    TenantLlmModelsSchema,
    TenantLlmSettingsSchema,
    TenantLlmTestResultSchema,
    UpdateTenantLlmSettingsSchema,
)

TEST_PROMPT = "Responde solo con la palabra: listo"


def build_llm_settings(tenant: Tenant) -> TenantLlmSettingsSchema:
    provider, model = describe_tenant_llm(tenant)
    return TenantLlmSettingsSchema(
        provider=provider,
        model=tenant.llm_model,
        region=tenant.llm_region,
        base_url=tenant.llm_base_url,
        has_api_key=bool(tenant.llm_api_key_encrypted),
        api_key_hint=tenant.llm_api_key_hint,
        effective_model=model,
        is_ready=is_tenant_llm_ready(tenant),
        options=[
            LlmProviderOptionSchema(
                provider=option,
                label=PROVIDER_LABELS[option],
                default_model=settings.bedrock_model_id if option == LlmProvider.PLATFORM else DEFAULT_MODELS[option],
                requires_api_key=option in API_KEY_REQUIRED,
            )
            for option in LlmProvider
        ],
    )


class TenantLlmSettingsService:
    def __init__(self, find_tenant_repository: FindTenantRepository, save_tenant_repository: SaveTenantRepository):
        self.find_tenant_repository = find_tenant_repository
        self.save_tenant_repository = save_tenant_repository

    async def _tenant(self, tenant_id: str) -> Tenant:
        tenant = await self.find_tenant_repository.execute(tenant_id)
        if tenant is None:
            raise NotFoundException(TENANT_NOT_FOUND_MESSAGE)
        return tenant

    async def get(self, tenant_id: str) -> TenantLlmSettingsSchema:
        return build_llm_settings(await self._tenant(tenant_id))

    async def update(self, tenant_id: str, request: UpdateTenantLlmSettingsSchema) -> TenantLlmSettingsSchema:
        tenant = await self._tenant(tenant_id)
        provider_changed = tenant.llm_provider != request.provider.value

        tenant.llm_provider = request.provider.value
        tenant.llm_model = request.model
        tenant.llm_region = request.region if request.provider == LlmProvider.BEDROCK else ""
        tenant.llm_base_url = request.base_url if request.provider in (LlmProvider.OPENAI, LlmProvider.ANTHROPIC, LlmProvider.GEMINI) else ""

        if request.api_key is not None or provider_changed:
            api_key = (request.api_key or "").strip()
            # Una clave de otro proveedor no sirve: al cambiar de proveedor sin clave nueva, se borra.
            tenant.llm_api_key_encrypted = encrypt_secret(settings.jwt_secret, api_key) if api_key else ""
            tenant.llm_api_key_hint = api_key[-4:] if len(api_key) >= 8 else ""

        if request.provider in API_KEY_REQUIRED and not tenant.llm_api_key_encrypted:
            raise BadRequestException("Este proveedor necesita una clave de API", "apiKey")

        return build_llm_settings(await self.save_tenant_repository.execute(tenant))

    async def test(self, tenant_id: str) -> TenantLlmTestResultSchema:
        tenant = await self._tenant(tenant_id)
        if not is_tenant_llm_ready(tenant):
            return TenantLlmTestResultSchema(
                ok=False,
                message="Falta configurar el proveedor, el modelo o la clave de API. Guarda los cambios antes de probar la conexión.",
                code="not_configured",
            )
        client = get_llm_client_for_tenant(tenant)
        try:
            response = await client.converse(
                "Eres un asistente de prueba.",
                [{"role": "user", "content": [{"text": TEST_PROMPT}]}],
                [],
                32,
            )
        except LlmUnavailableError as error:
            return TenantLlmTestResultSchema(ok=False, message=error.message, code=error.code, detail=error.detail)
        text = " ".join(block.get("text", "") for block in response["message"].get("content", [])).strip()
        return TenantLlmTestResultSchema(ok=True, message=f"El modelo respondió: «{text[:120] or '(vacío)'}»")

    async def list_models(self, tenant_id: str, request: ListTenantLlmModelsSchema) -> TenantLlmModelsSchema:
        tenant = await self._tenant(tenant_id)
        provider = request.provider
        default_model = DEFAULT_MODELS.get(provider)
        if provider == LlmProvider.PLATFORM:
            return TenantLlmModelsSchema(models=[], source="catalog")

        api_key = (request.api_key or "").strip()
        if not api_key and tenant.llm_provider == provider.value and tenant.llm_api_key_encrypted:
            api_key = decrypt_secret(settings.jwt_secret, tenant.llm_api_key_encrypted)
        region = request.region or tenant.llm_region or settings.aws_region

        fallback = TenantLlmModelsSchema(
            models=[LlmModelOptionSchema(id=item.id, label=item.label) for item in fallback_models(provider, default_model)],
            source="catalog",
        )
        if provider in API_KEY_REQUIRED and not api_key:
            fallback.message = "Ingresa la clave de API para ver todos los modelos disponibles del proveedor."
            fallback.code = "api_key_missing"
            return fallback
        try:
            found = await list_provider_models(provider, api_key or None, request.base_url, region)
        except LlmUnavailableError as error:
            fallback.message = f"No se pudo obtener la lista del proveedor. {error.message}"
            fallback.code = error.code
            return fallback
        if not found:
            fallback.message = "El proveedor no devolvió modelos compatibles con el asistente."
            fallback.code = "empty_list"
            return fallback
        return TenantLlmModelsSchema(models=[LlmModelOptionSchema(id=item.id, label=item.label) for item in found], source="live")
