"""Adaptadores de proveedores de modelos.

El asistente guarda la conversación en formato Bedrock Converse (bloques text, image, document,
toolUse y toolResult). Cada adaptador traduce ese formato al de su API y la respuesta de vuelta.
Las funciones de traducción son puras para poder probarlas sin red.
"""

import base64
import json
import logging
from typing import Any
from urllib.parse import urlparse

import httpx

from src.core.clients.llm_errors import (
    build_error,
    classify_http_error,
    classify_network_error,
    empty_response_error,
)

logger = logging.getLogger(__name__)

HTTP_TIMEOUT = httpx.Timeout(120.0, connect=10.0)
IMAGE_MEDIA_TYPES = {"jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp", "gif": "image/gif"}


def _count(value: Any) -> int:
    return value if isinstance(value, int) and value > 0 else 0


def normalize_usage(provider: str, usage: dict | None) -> dict:
    """Unifica el consumo de cada proveedor a {"inputTokens", "outputTokens"}."""
    usage = usage or {}
    if provider == "anthropic":
        # La entrada incluye lo que se leyó o escribió en la caché del prompt.
        input_tokens = sum(_count(usage.get(key)) for key in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
        output_tokens = _count(usage.get("output_tokens"))
    elif provider == "openai":
        input_tokens = _count(usage.get("prompt_tokens"))
        output_tokens = _count(usage.get("completion_tokens"))
    elif provider == "gemini":
        input_tokens = _count(usage.get("promptTokenCount"))
        # Los tokens de razonamiento se cobran como salida.
        output_tokens = _count(usage.get("candidatesTokenCount")) + _count(usage.get("thoughtsTokenCount"))
    else:
        input_tokens = _count(usage.get("inputTokens"))
        output_tokens = _count(usage.get("outputTokens"))
    return {"inputTokens": input_tokens, "outputTokens": output_tokens}


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


def _tool_result_text(result: dict) -> str:
    parts = []
    for item in result.get("content", []):
        if "json" in item:
            parts.append(json.dumps(item["json"], ensure_ascii=False, default=str))
        elif "text" in item:
            parts.append(item["text"])
    return "\n".join(parts)


async def _post(provider: str, model: str, url: str, headers: dict, body: dict) -> dict:
    try:
        async with httpx.AsyncClient(timeout=HTTP_TIMEOUT) as client:
            response = await client.post(url, headers=headers, json=body)
    except httpx.HTTPError as error:
        logger.error("LLM provider unreachable: provider=%s error_type=%s", provider, type(error).__name__)
        raise classify_network_error(provider, model, error, urlparse(url).netloc) from error
    if response.status_code >= 400:
        logger.error("LLM provider error: provider=%s status=%s", provider, response.status_code)
        raise classify_http_error(provider, model, response.status_code, response.text)
    try:
        return response.json()
    except ValueError as error:
        raise build_error(provider, model, "invalid_response", "el servidor respondió algo que no es JSON.", "Si usas una URL base propia, revisa que apunte a la API del proveedor.") from error


def _tool_names_by_id(messages: list[dict]) -> dict[str, str]:
    return {
        block["toolUse"]["toolUseId"]: block["toolUse"]["name"]
        for message in messages
        for block in message["content"]
        if "toolUse" in block
    }


# ---------------------------------------------------------------- Anthropic (Claude)


def to_anthropic_request(model: str, system: str, messages: list[dict], tools: list[dict], max_tokens: int) -> dict:
    converted = []
    for message in messages:
        content: list[dict] = []
        for block in message["content"]:
            if "text" in block:
                if block["text"]:
                    content.append({"type": "text", "text": block["text"]})
            elif "image" in block:
                image = block["image"]
                content.append({
                    "type": "image",
                    "source": {"type": "base64", "media_type": IMAGE_MEDIA_TYPES[image["format"]], "data": _b64(image["source"]["bytes"])},
                })
            elif "document" in block:
                content.append({
                    "type": "document",
                    "source": {"type": "base64", "media_type": "application/pdf", "data": _b64(block["document"]["source"]["bytes"])},
                })
            elif "toolUse" in block:
                tool_use = block["toolUse"]
                content.append({"type": "tool_use", "id": tool_use["toolUseId"], "name": tool_use["name"], "input": tool_use.get("input") or {}})
            elif "toolResult" in block:
                result = block["toolResult"]
                content.append({
                    "type": "tool_result",
                    "tool_use_id": result["toolUseId"],
                    "content": _tool_result_text(result),
                    "is_error": result.get("status") == "error",
                })
        if content:
            converted.append({"role": message["role"], "content": content})

    request = {"model": model, "max_tokens": max_tokens, "system": system, "messages": converted, "temperature": 0.2}
    if tools:
        request["tools"] = [
            {"name": spec["toolSpec"]["name"], "description": spec["toolSpec"]["description"], "input_schema": spec["toolSpec"]["inputSchema"]["json"]}
            for spec in tools
        ]
    return request


def from_anthropic_response(data: dict, model: str = "") -> dict:
    content = []
    for block in data.get("content", []):
        if block.get("type") == "text":
            content.append({"text": block.get("text", "")})
        elif block.get("type") == "tool_use":
            content.append({"toolUse": {"toolUseId": block["id"], "name": block["name"], "input": block.get("input") or {}}})
    if not content:
        raise empty_response_error("anthropic", model, data.get("stop_reason"))
    stop = "tool_use" if data.get("stop_reason") == "tool_use" else "end_turn"
    return {"message": {"role": "assistant", "content": content}, "stopReason": stop, "usage": normalize_usage("anthropic", data.get("usage"))}


class AnthropicLlmClient:
    def __init__(self, api_key: str, model: str, base_url: str | None = None):
        self.api_key = api_key
        self.model = model
        self.base_url = (base_url or "https://api.anthropic.com").rstrip("/")

    async def converse(self, system: str, messages: list[dict], tools: list[dict], max_tokens: int) -> dict:
        data = await _post(
            "anthropic",
            self.model,
            f"{self.base_url}/v1/messages",
            {"x-api-key": self.api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
            to_anthropic_request(self.model, system, messages, tools, max_tokens),
        )
        return from_anthropic_response(data, self.model)


# ---------------------------------------------------------------- OpenAI y compatibles (Chat Completions)


def to_openai_request(model: str, system: str, messages: list[dict], tools: list[dict], max_tokens: int) -> dict:
    converted: list[dict] = [{"role": "system", "content": system}]
    for message in messages:
        if message["role"] == "assistant":
            text = "".join(block.get("text", "") for block in message["content"] if "text" in block)
            tool_calls = [
                {
                    "id": block["toolUse"]["toolUseId"],
                    "type": "function",
                    "function": {"name": block["toolUse"]["name"], "arguments": json.dumps(block["toolUse"].get("input") or {}, ensure_ascii=False)},
                }
                for block in message["content"]
                if "toolUse" in block
            ]
            entry: dict[str, Any] = {"role": "assistant", "content": text or None}
            if tool_calls:
                entry["tool_calls"] = tool_calls
            converted.append(entry)
            continue

        parts: list[dict] = []
        for block in message["content"]:
            if "toolResult" in block:
                result = block["toolResult"]
                converted.append({"role": "tool", "tool_call_id": result["toolUseId"], "content": _tool_result_text(result)})
            elif "text" in block and block["text"]:
                parts.append({"type": "text", "text": block["text"]})
            elif "image" in block:
                image = block["image"]
                parts.append({"type": "image_url", "image_url": {"url": f"data:{IMAGE_MEDIA_TYPES[image['format']]};base64,{_b64(image['source']['bytes'])}"}})
            elif "document" in block:
                document = block["document"]
                parts.append({"type": "file", "file": {"filename": f"{document['name']}.pdf", "file_data": f"data:application/pdf;base64,{_b64(document['source']['bytes'])}"}})
        if parts:
            converted.append({"role": "user", "content": parts})

    request: dict[str, Any] = {"model": model, "messages": converted, "max_completion_tokens": max_tokens}
    if tools:
        request["tools"] = [
            {"type": "function", "function": {"name": spec["toolSpec"]["name"], "description": spec["toolSpec"]["description"], "parameters": spec["toolSpec"]["inputSchema"]["json"]}}
            for spec in tools
        ]
    return request


def from_openai_response(data: dict, model: str = "") -> dict:
    choice = (data.get("choices") or [{}])[0]
    message = choice.get("message") or {}
    content: list[dict] = []
    if message.get("content"):
        content.append({"text": message["content"]})
    for call in message.get("tool_calls") or []:
        try:
            arguments = json.loads(call["function"].get("arguments") or "{}")
        except json.JSONDecodeError:
            arguments = {}
        content.append({"toolUse": {"toolUseId": call["id"], "name": call["function"]["name"], "input": arguments if isinstance(arguments, dict) else {}}})
    if not content:
        raise empty_response_error("openai", model, choice.get("finish_reason"))
    has_tools = any("toolUse" in block for block in content)
    return {"message": {"role": "assistant", "content": content}, "stopReason": "tool_use" if has_tools else "end_turn", "usage": normalize_usage("openai", data.get("usage"))}


class OpenAiLlmClient:
    def __init__(self, api_key: str, model: str, base_url: str | None = None):
        self.api_key = api_key
        self.model = model
        self.base_url = (base_url or "https://api.openai.com/v1").rstrip("/")

    async def converse(self, system: str, messages: list[dict], tools: list[dict], max_tokens: int) -> dict:
        data = await _post(
            "openai",
            self.model,
            f"{self.base_url}/chat/completions",
            {"authorization": f"Bearer {self.api_key}", "content-type": "application/json"},
            to_openai_request(self.model, system, messages, tools, max_tokens),
        )
        return from_openai_response(data, self.model)


# ---------------------------------------------------------------- Gemini (generateContent)


def to_gemini_request(system: str, messages: list[dict], tools: list[dict], max_tokens: int) -> dict:
    names = _tool_names_by_id(messages)
    contents = []
    for message in messages:
        parts: list[dict] = []
        for block in message["content"]:
            if "text" in block and block["text"]:
                parts.append({"text": block["text"]})
            elif "image" in block:
                image = block["image"]
                parts.append({"inlineData": {"mimeType": IMAGE_MEDIA_TYPES[image["format"]], "data": _b64(image["source"]["bytes"])}})
            elif "document" in block:
                parts.append({"inlineData": {"mimeType": "application/pdf", "data": _b64(block["document"]["source"]["bytes"])}})
            elif "toolUse" in block:
                tool_use = block["toolUse"]
                part: dict[str, Any] = {"functionCall": {"name": tool_use["name"], "args": tool_use.get("input") or {}}}
                # Gemini 3 exige devolver la firma de pensamiento de cada llamada a función.
                if tool_use.get("thoughtSignature"):
                    part["thoughtSignature"] = tool_use["thoughtSignature"]
                parts.append(part)
            elif "toolResult" in block:
                result = block["toolResult"]
                parts.append({
                    "functionResponse": {
                        "name": names.get(result["toolUseId"], "tool"),
                        "response": {"result": _tool_result_text(result), "isError": result.get("status") == "error"},
                    }
                })
        if parts:
            contents.append({"role": "model" if message["role"] == "assistant" else "user", "parts": parts})

    request: dict[str, Any] = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": contents,
        "generationConfig": {"maxOutputTokens": max_tokens, "temperature": 0.2},
    }
    if tools:
        request["tools"] = [{
            "functionDeclarations": [
                {"name": spec["toolSpec"]["name"], "description": spec["toolSpec"]["description"], "parametersJsonSchema": spec["toolSpec"]["inputSchema"]["json"]}
                for spec in tools
            ]
        }]
    return request


def from_gemini_response(data: dict, model: str = "") -> dict:
    candidate = (data.get("candidates") or [{}])[0]
    content: list[dict] = []
    for index, part in enumerate((candidate.get("content") or {}).get("parts") or []):
        if part.get("thought"):
            continue
        if "text" in part and part["text"]:
            content.append({"text": part["text"]})
        elif "functionCall" in part:
            call = part["functionCall"]
            tool_use = {"toolUseId": call.get("id") or f"gemini-{index}-{call['name']}", "name": call["name"], "input": call.get("args") or {}}
            if part.get("thoughtSignature"):
                tool_use["thoughtSignature"] = part["thoughtSignature"]
            content.append({"toolUse": tool_use})
    if not content:
        block_reason = (data.get("promptFeedback") or {}).get("blockReason")
        raise empty_response_error("gemini", model, block_reason or candidate.get("finishReason"))
    has_tools = any("toolUse" in block for block in content)
    return {"message": {"role": "assistant", "content": content}, "stopReason": "tool_use" if has_tools else "end_turn", "usage": normalize_usage("gemini", data.get("usageMetadata"))}


class GeminiLlmClient:
    def __init__(self, api_key: str, model: str, base_url: str | None = None):
        self.api_key = api_key
        self.model = model
        self.base_url = (base_url or "https://generativelanguage.googleapis.com/v1beta").rstrip("/")

    async def converse(self, system: str, messages: list[dict], tools: list[dict], max_tokens: int) -> dict:
        data = await _post(
            "gemini",
            self.model,
            f"{self.base_url}/models/{self.model}:generateContent",
            {"x-goog-api-key": self.api_key, "content-type": "application/json"},
            to_gemini_request(system, messages, tools, max_tokens),
        )
        return from_gemini_response(data, self.model)


# ---------------------------------------------------------------- Bedrock con clave de API (REST Converse)


def to_bedrock_rest_request(system: str, messages: list[dict], tools: list[dict], max_tokens: int) -> dict:
    """El REST de Converse recibe los bytes en base64 y no acepta campos propios de otros proveedores."""
    converted = []
    for message in messages:
        content = []
        for block in message["content"]:
            if "image" in block:
                image = block["image"]
                content.append({"image": {"format": image["format"], "source": {"bytes": _b64(image["source"]["bytes"])}}})
            elif "document" in block:
                document = block["document"]
                content.append({"document": {"format": "pdf", "name": document["name"], "source": {"bytes": _b64(document["source"]["bytes"])}}})
            elif "toolUse" in block:
                tool_use = block["toolUse"]
                content.append({"toolUse": {"toolUseId": tool_use["toolUseId"], "name": tool_use["name"], "input": tool_use.get("input") or {}}})
            else:
                content.append(block)
        converted.append({"role": message["role"], "content": content})
    request: dict[str, Any] = {
        "system": [{"text": system}],
        "messages": converted,
        "inferenceConfig": {"maxTokens": max_tokens, "temperature": 0.2},
    }
    if tools:
        request["toolConfig"] = {"tools": tools}
    return request


class BedrockApiKeyLlmClient:
    def __init__(self, api_key: str, model: str, region: str):
        self.api_key = api_key
        self.model = model
        self.region = region

    async def converse(self, system: str, messages: list[dict], tools: list[dict], max_tokens: int) -> dict:
        data = await _post(
            "bedrock",
            self.model,
            f"https://bedrock-runtime.{self.region}.amazonaws.com/model/{self.model}/converse",
            {"authorization": f"Bearer {self.api_key}", "content-type": "application/json"},
            to_bedrock_rest_request(system, messages, tools, max_tokens),
        )
        return {"message": data["output"]["message"], "stopReason": data.get("stopReason", "end_turn"), "usage": normalize_usage("bedrock", data.get("usage"))}
