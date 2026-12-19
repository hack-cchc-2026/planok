"""Traduce las fallas de los proveedores de modelos a mensajes claros.

Cada mensaje dice qué falló, qué hacer y, si el proveedor lo entregó, su explicación (sin claves).
Las funciones son puras para poder probarlas sin red.
"""

import json
import re

import httpx

from src.core.clients.llm_client import LlmUnavailableError

PROVIDER_NAMES = {
    "anthropic": "Anthropic",
    "openai": "OpenAI",
    "gemini": "Google Gemini",
    "bedrock": "Amazon Bedrock",
}
MAX_DETAIL_LENGTH = 300
SECRET_PATTERN = re.compile(r"(sk-[A-Za-z0-9_*\-]{6,}|AIza[0-9A-Za-z_\-]{20,}|Bearer\s+\S+|ABSK[A-Za-z0-9+/=_\-]{8,})")


def sanitize_detail(text: str) -> str:
    """Quita claves y recorta el texto que viene del proveedor."""
    text = SECRET_PATTERN.sub("[clave oculta]", " ".join(text.split()))
    return text if len(text) <= MAX_DETAIL_LENGTH else text[: MAX_DETAIL_LENGTH - 1] + "…"


def extract_provider_message(body: str) -> str:
    try:
        data = json.loads(body)
    except (ValueError, TypeError):
        return sanitize_detail(body)
    if isinstance(data, list) and data:
        data = data[0]
    if isinstance(data, dict):
        error = data.get("error", data)
        if isinstance(error, dict):
            message = error.get("message") or error.get("detail") or ""
        else:
            message = error if isinstance(error, str) else data.get("message", "")
        if isinstance(message, str) and message:
            return sanitize_detail(message)
    return sanitize_detail(body)


def _subject(provider: str, model: str) -> str:
    name = PROVIDER_NAMES.get(provider, provider)
    return f"{name} (modelo {model})" if model else name


def build_error(provider: str, model: str, code: str, problem: str, action: str, detail: str = "") -> LlmUnavailableError:
    message = f"{_subject(provider, model)}: {problem} {action}".strip()
    if detail:
        message += f" Detalle del proveedor: «{detail}»."
    return LlmUnavailableError(message, code=code, detail=detail)


def classify_http_error(provider: str, model: str, status: int, body: str) -> LlmUnavailableError:
    detail = extract_provider_message(body)
    low = body.lower()

    def error(code: str, problem: str, action: str) -> LlmUnavailableError:
        return build_error(provider, model, code, problem, action, detail)

    key_markers = ("api key not valid", "api_key_invalid", "incorrect api key", "invalid x-api-key", "invalid_api_key", "invalid api key")
    if status == 401 or any(marker in low for marker in key_markers):
        return error("invalid_api_key", "la clave de API no es válida, está vencida o fue revocada.", "Genera una clave nueva en el proveedor y guárdala en el backoffice.")
    if status == 403:
        if "location" in low or "region" in low or "country" in low:
            return error("region_not_supported", "el proveedor no atiende solicitudes desde esta ubicación.", "Usa otra región o un proxy permitido (URL base).")
        return error("forbidden", "la clave es válida, pero no tiene permiso para usar este modelo.", "Revisa los permisos del proyecto o la cuenta en el proveedor.")
    if status == 402 or "credit balance" in low or "insufficient_quota" in low or "billing" in low:
        return error("quota_exceeded", "la cuenta no tiene saldo o cuota disponible.", "Recarga saldo o revisa el plan de facturación en el proveedor.")
    if status == 404:
        return error("model_not_found", "el modelo no existe o la cuenta no tiene acceso a él.", "Elige otro modelo en el backoffice. Si usas una URL base propia, revisa que sea correcta.")
    if status == 413 or (status == 400 and any(marker in low for marker in ("too long", "too large", "context length", "context window", "maximum context", "token limit"))):
        return error("context_too_long", "la conversación o los archivos adjuntos son demasiado grandes para el modelo.", "Inicia una conversación nueva o adjunta archivos más livianos.")
    if status == 400 and "model" in low and any(marker in low for marker in ("not found", "does not exist", "invalid model", "not supported", "unknown model")):
        return error("model_not_found", "el modelo configurado no es válido.", "Elige otro modelo de la lista en el backoffice.")
    if status == 429:
        if any(marker in low for marker in ("quota", "billing", "insufficient", "credit", "exceeded your current")):
            return error("quota_exceeded", "se agotó la cuota o el saldo de la cuenta.", "Revisa el plan y los límites en el proveedor.")
        return error("rate_limited", "se superó el límite de solicitudes por minuto.", "Espera unos segundos e intenta de nuevo.")
    if status in (408, 504):
        return error("timeout", "el proveedor tardó demasiado en responder.", "Intenta de nuevo; si persiste, prueba un modelo más liviano.")
    if status in (500, 502, 503, 529):
        return error("provider_overloaded", "el proveedor está saturado o con una falla temporal.", "Intenta de nuevo en unos minutos.")
    if status == 400:
        return error("bad_request", "el proveedor rechazó la solicitud.", "Si ocurre siempre, prueba con otro modelo.")
    return error("http_error", f"el proveedor respondió con el error HTTP {status}.", "Intenta de nuevo; si persiste, revisa la configuración del modelo.")


def classify_network_error(provider: str, model: str, error: httpx.HTTPError, base_url: str = "") -> LlmUnavailableError:
    where = f" ({base_url})" if base_url else ""
    if isinstance(error, httpx.TimeoutException):
        return build_error(provider, model, "timeout", "el proveedor no respondió a tiempo.", "Intenta de nuevo; si persiste, prueba un modelo más liviano.")
    if isinstance(error, httpx.ConnectError):
        return build_error(provider, model, "unreachable", f"no se pudo conectar con el servidor{where}.", "Revisa la URL base, el DNS y que el servidor tenga salida a internet.")
    return build_error(provider, model, "network_error", "falló la comunicación con el proveedor.", f"Intenta de nuevo. Tipo de error: {type(error).__name__}.")


BEDROCK_CODES = {
    "AccessDeniedException": ("forbidden", "las credenciales no tienen permiso para invocar este modelo.", "Habilita el acceso al modelo en Bedrock y permite bedrock:InvokeModel en el rol o la clave."),
    "UnrecognizedClientException": ("invalid_api_key", "las credenciales de AWS no son válidas.", "Revisa la clave de Bedrock o el rol de IAM del servidor."),
    "ExpiredTokenException": ("invalid_api_key", "las credenciales de AWS vencieron.", "Renueva la clave de Bedrock o las credenciales del servidor."),
    "ResourceNotFoundException": ("model_not_found", "el modelo no existe en esta región o no está habilitado.", "Elige otro modelo o cambia la región del proveedor."),
    "ModelNotReadyException": ("provider_overloaded", "el modelo todavía no está listo.", "Intenta de nuevo en unos segundos."),
    "ModelTimeoutException": ("timeout", "el modelo tardó demasiado en responder.", "Intenta de nuevo."),
    "ThrottlingException": ("rate_limited", "se superó el límite de solicitudes.", "Espera unos segundos e intenta de nuevo."),
    "ServiceQuotaExceededException": ("quota_exceeded", "se agotó la cuota de la cuenta de AWS.", "Pide un aumento de cuota en Service Quotas."),
    "ServiceUnavailableException": ("provider_overloaded", "Bedrock no está disponible por ahora.", "Intenta de nuevo en unos minutos."),
    "InternalServerException": ("provider_overloaded", "Bedrock tuvo una falla interna.", "Intenta de nuevo en unos minutos."),
    "ModelErrorException": ("provider_error", "el modelo falló al procesar la solicitud.", "Intenta de nuevo."),
}


def classify_bedrock_client_error(model: str, error_code: str, message: str) -> LlmUnavailableError:
    detail = sanitize_detail(message)
    if error_code == "ValidationException":
        low = message.lower()
        if "on-demand throughput" in low or "inference profile" in low:
            return build_error("bedrock", model, "model_not_found", "este modelo no se puede invocar directamente en esta región.", "Elige el perfil de inferencia (el que empieza con us., eu. o global.) en la lista.", detail)
        if "too long" in low or "too large" in low or "context" in low:
            return build_error("bedrock", model, "context_too_long", "la conversación o los archivos adjuntos son demasiado grandes.", "Inicia una conversación nueva o adjunta archivos más livianos.", detail)
        return build_error("bedrock", model, "bad_request", "Bedrock rechazó la solicitud.", "Revisa el modelo y la región configurados.", detail)
    code, problem, action = BEDROCK_CODES.get(error_code, ("provider_error", f"Bedrock respondió con el error {error_code or 'desconocido'}.", "Intenta de nuevo; si persiste, revisa la configuración."))
    return build_error("bedrock", model, code, problem, action, detail)


def classify_bedrock_transport_error(model: str, error: Exception) -> LlmUnavailableError:
    name = type(error).__name__
    if name in ("NoCredentialsError", "PartialCredentialsError"):
        return build_error("bedrock", model, "no_credentials", "el servidor no tiene credenciales de AWS.", "Configura el rol de IAM del servidor o guarda una clave de API de Bedrock.")
    if name in ("EndpointConnectionError", "ConnectTimeoutError"):
        return build_error("bedrock", model, "unreachable", "no se pudo conectar con Bedrock.", "Revisa la región configurada y la salida a internet del servidor.")
    if name == "ReadTimeoutError":
        return build_error("bedrock", model, "timeout", "Bedrock no respondió a tiempo.", "Intenta de nuevo.")
    return build_error("bedrock", model, "aws_config", "la configuración de AWS no es válida.", f"Revisa la región y las credenciales. Tipo de error: {name}.")


def empty_response_error(provider: str, model: str, reason: str | None) -> LlmUnavailableError:
    """El modelo respondió sin texto ni herramientas; `reason` es el motivo de término del proveedor."""
    reason_key = (reason or "").lower()
    if reason_key in ("safety", "content_filter", "refusal", "prohibited_content", "blocklist", "spii", "recitation", "image_safety"):
        return build_error(provider, model, "blocked", "el filtro de seguridad del proveedor bloqueó la respuesta.", "Reformula la pregunta.", sanitize_detail(reason or ""))
    if reason_key in ("max_tokens", "length", "max_output_tokens"):
        return build_error(provider, model, "truncated", "la respuesta se cortó antes de empezar porque se alcanzó el máximo de tokens.", "Pide algo más acotado o sube el máximo de tokens del asistente.", sanitize_detail(reason or ""))
    return build_error(provider, model, "empty_response", "el modelo no entregó ninguna respuesta.", "Reformula la pregunta o intenta de nuevo.", sanitize_detail(reason or ""))
