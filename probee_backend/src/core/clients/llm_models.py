"""Lista los modelos disponibles de cada proveedor.

Con una clave válida se consulta la API del proveedor, así la lista siempre está al día.
Sin clave, o si la consulta falla, se usa un catálogo mínimo (`FALLBACK_MODELS`).
"""

import asyncio
import logging
from dataclasses import dataclass
from urllib.parse import urlparse

import httpx

from src.core.clients.llm_errors import (
    build_error,
    classify_bedrock_client_error,
    classify_bedrock_transport_error,
    classify_http_error,
    classify_network_error,
)
from src.shared.enums.llm_provider_enum import LlmProvider

logger = logging.getLogger(__name__)

LIST_TIMEOUT = httpx.Timeout(20.0, connect=10.0)
MAX_PAGES = 5

# Usados solo si no se puede consultar al proveedor. La fuente de verdad es la consulta en vivo.
FALLBACK_MODELS: dict[LlmProvider, list[str]] = {
    LlmProvider.BEDROCK: ["us.anthropic.claude-sonnet-4-6"],
    LlmProvider.ANTHROPIC: ["claude-opus-4-6", "claude-sonnet-4-6", "claude-haiku-4-5"],
    LlmProvider.OPENAI: ["gpt-5.5", "gpt-5-mini"],
    LlmProvider.GEMINI: ["gemini-3-flash-preview"],
}

OPENAI_EXCLUDED = (
    "embedding", "whisper", "tts", "dall-e", "moderation", "audio", "realtime", "transcribe",
    "image", "sora", "davinci", "babbage", "search", "computer-use", "codex",
)
GEMINI_EXCLUDED = ("tts", "image", "embedding", "live", "audio", "computer-use", "robotics", "aqa")


@dataclass(frozen=True)
class ModelOption:
    id: str
    label: str


def _unique(options: list[ModelOption]) -> list[ModelOption]:
    seen: set[str] = set()
    result = []
    for option in options:
        if option.id not in seen:
            seen.add(option.id)
            result.append(option)
    return result


def parse_anthropic_models(data: dict) -> list[ModelOption]:
    return _unique([ModelOption(item["id"], item.get("display_name") or item["id"]) for item in data.get("data", []) if item.get("id")])


def parse_openai_models(data: dict, filter_chat_only: bool) -> list[ModelOption]:
    items = sorted(data.get("data", []), key=lambda item: item.get("created") or 0, reverse=True)
    ids = [item["id"] for item in items if item.get("id")]
    if filter_chat_only:
        ids = [model for model in ids if not any(word in model.lower() for word in OPENAI_EXCLUDED) and not model.startswith("ft:")]
    return _unique([ModelOption(model, model) for model in ids])


def parse_gemini_models(pages: list[dict]) -> list[ModelOption]:
    options = []
    for page in pages:
        for item in page.get("models", []):
            model = item.get("name", "").removeprefix("models/")
            if not model.startswith("gemini") or any(word in model for word in GEMINI_EXCLUDED):
                continue
            if "generateContent" not in item.get("supportedGenerationMethods", []):
                continue
            options.append(ModelOption(model, item.get("displayName") or model))
    # Los más nuevos primero: el número de versión más alto aparece antes.
    return _unique(sorted(options, key=lambda option: option.id, reverse=True))


def parse_bedrock_models(profiles: dict, foundation: dict) -> list[ModelOption]:
    options = [
        ModelOption(item["inferenceProfileId"], item.get("inferenceProfileName") or item["inferenceProfileId"])
        for item in profiles.get("inferenceProfileSummaries", [])
        if item.get("inferenceProfileId") and item.get("status", "ACTIVE") == "ACTIVE"
    ]
    options += [
        ModelOption(item["modelId"], item.get("modelName") or item["modelId"])
        for item in foundation.get("modelSummaries", [])
        if item.get("modelId")
        and "TEXT" in item.get("outputModalities", [])
        and "ON_DEMAND" in item.get("inferenceTypesSupported", [])
        and item.get("modelLifecycle", {}).get("status", "ACTIVE") == "ACTIVE"
    ]
    return _unique(options)


async def _get(provider: str, url: str, headers: dict, params: dict | None = None) -> dict:
    try:
        async with httpx.AsyncClient(timeout=LIST_TIMEOUT) as client:
            response = await client.get(url, headers=headers, params=params)
    except httpx.HTTPError as error:
        logger.error("LLM model list unreachable: provider=%s error_type=%s", provider, type(error).__name__)
        raise classify_network_error(provider, "", error, urlparse(url).netloc) from error
    if response.status_code >= 400:
        logger.error("LLM model list error: provider=%s status=%s", provider, response.status_code)
        raise classify_http_error(provider, "", response.status_code, response.text)
    try:
        return response.json()
    except ValueError as error:
        raise build_error(provider, "", "invalid_response", "el servidor respondió algo que no es JSON.", "Si usas una URL base propia, revisa que apunte a la API del proveedor.") from error


async def _list_gemini(api_key: str, base_url: str) -> list[ModelOption]:
    pages: list[dict] = []
    token = ""
    for _ in range(MAX_PAGES):
        params = {"pageSize": 1000, **({"pageToken": token} if token else {})}
        page = await _get("gemini", f"{base_url}/models", {"x-goog-api-key": api_key}, params)
        pages.append(page)
        token = page.get("nextPageToken", "")
        if not token:
            break
    return parse_gemini_models(pages)


async def _list_bedrock_rest(api_key: str, region: str) -> list[ModelOption]:
    headers = {"authorization": f"Bearer {api_key}"}
    root = f"https://bedrock.{region}.amazonaws.com"
    profiles = await _get("bedrock", f"{root}/inference-profiles", headers, {"maxResults": 1000})
    try:
        foundation = await _get("bedrock", f"{root}/foundation-models", headers, {"byOutputModality": "TEXT", "byInferenceType": "ON_DEMAND"})
    except Exception:  # El listado de perfiles ya sirve; los modelos base son un complemento.
        foundation = {}
    return parse_bedrock_models(profiles, foundation)


async def _list_bedrock_iam(region: str) -> list[ModelOption]:
    import boto3
    from botocore.exceptions import BotoCoreError, ClientError

    def call() -> list[ModelOption]:
        client = boto3.client("bedrock", region_name=region)
        profiles = client.list_inference_profiles(maxResults=1000)
        try:
            foundation = client.list_foundation_models(byOutputModality="TEXT", byInferenceType="ON_DEMAND")
        except (BotoCoreError, ClientError):
            foundation = {}
        return parse_bedrock_models(profiles, foundation)

    try:
        return await asyncio.to_thread(call)
    except ClientError as error:
        details = error.response.get("Error", {})
        raise classify_bedrock_client_error("", details.get("Code", ""), details.get("Message", "")) from error
    except BotoCoreError as error:
        raise classify_bedrock_transport_error("", error) from error


async def list_provider_models(provider: LlmProvider, api_key: str | None, base_url: str, region: str) -> list[ModelOption]:
    """Consulta al proveedor. Lanza LlmUnavailableError con un mensaje legible si falla."""
    if provider == LlmProvider.ANTHROPIC:
        root = (base_url or "https://api.anthropic.com").rstrip("/")
        data = await _get("anthropic", f"{root}/v1/models", {"x-api-key": api_key or "", "anthropic-version": "2023-06-01"}, {"limit": 1000})
        return parse_anthropic_models(data)
    if provider == LlmProvider.OPENAI:
        root = (base_url or "https://api.openai.com/v1").rstrip("/")
        data = await _get("openai", f"{root}/models", {"authorization": f"Bearer {api_key or ''}"})
        return parse_openai_models(data, filter_chat_only=not base_url)
    if provider == LlmProvider.GEMINI:
        return await _list_gemini(api_key or "", (base_url or "https://generativelanguage.googleapis.com/v1beta").rstrip("/"))
    if provider == LlmProvider.BEDROCK:
        if api_key:
            return await _list_bedrock_rest(api_key, region)
        return await _list_bedrock_iam(region)
    return []


def fallback_models(provider: LlmProvider, default_model: str | None) -> list[ModelOption]:
    ids = list(FALLBACK_MODELS.get(provider, []))
    if default_model and default_model not in ids:
        ids.insert(0, default_model)
    return [ModelOption(model, model) for model in ids]
