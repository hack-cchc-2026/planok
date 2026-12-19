import base64
from types import SimpleNamespace

import pytest

from src.core.clients.llm_client import BedrockLlmClient, DisabledLlmClient
from src.core.clients.llm_providers import (
    AnthropicLlmClient,
    BedrockApiKeyLlmClient,
    GeminiLlmClient,
    OpenAiLlmClient,
    from_anthropic_response,
    from_gemini_response,
    from_openai_response,
    to_anthropic_request,
    to_bedrock_rest_request,
    to_gemini_request,
    to_openai_request,
)
from src.core.clients.tenant_llm_factory import get_llm_client_for_tenant, is_tenant_llm_ready
from src.core.config import settings
from src.shared.helpers.auth.secret_box_helper import decrypt_secret, encrypt_secret

TOOLS = [{"toolSpec": {"name": "get_dashboard", "description": "Panel", "inputSchema": {"json": {"type": "object", "properties": {}}}}}]
HISTORY = [
    {"role": "user", "content": [{"text": "¿Cómo vamos?"}, {"image": {"format": "png", "source": {"bytes": b"img"}}}]},
    {"role": "assistant", "content": [{"text": "Reviso."}, {"toolUse": {"toolUseId": "t1", "name": "get_dashboard", "input": {}, "thoughtSignature": "sig"}}]},
    {"role": "user", "content": [{"toolResult": {"toolUseId": "t1", "content": [{"json": {"actualProgress": 27}}], "status": "success"}}]},
]


class TestAnthropicAdapter:
    @pytest.mark.unit
    def test_translates_history_tools_and_images(self):
        request = to_anthropic_request("claude-x", "sys", HISTORY, TOOLS, 100)

        assert request["system"] == "sys" and request["max_tokens"] == 100
        assert request["messages"][0]["content"][1]["source"] == {"type": "base64", "media_type": "image/png", "data": base64.b64encode(b"img").decode()}
        assert request["messages"][1]["content"][1] == {"type": "tool_use", "id": "t1", "name": "get_dashboard", "input": {}}
        assert request["messages"][2]["content"][0] == {"type": "tool_result", "tool_use_id": "t1", "content": '{"actualProgress": 27}', "is_error": False}
        assert request["tools"][0]["input_schema"] == {"type": "object", "properties": {}}

    @pytest.mark.unit
    def test_reads_tool_use_response(self):
        response = from_anthropic_response({"stop_reason": "tool_use", "content": [{"type": "tool_use", "id": "a", "name": "x", "input": {"k": 1}}]})

        assert response["stopReason"] == "tool_use"
        assert response["message"]["content"][0]["toolUse"] == {"toolUseId": "a", "name": "x", "input": {"k": 1}}


class TestOpenAiAdapter:
    @pytest.mark.unit
    def test_translates_tool_calls_and_tool_results(self):
        request = to_openai_request("gpt-x", "sys", HISTORY, TOOLS, 100)
        roles = [message["role"] for message in request["messages"]]

        assert roles == ["system", "user", "assistant", "tool"]
        assert request["messages"][1]["content"][1]["image_url"]["url"].startswith("data:image/png;base64,")
        assert request["messages"][2]["tool_calls"][0]["function"] == {"name": "get_dashboard", "arguments": "{}"}
        assert request["messages"][3] == {"role": "tool", "tool_call_id": "t1", "content": '{"actualProgress": 27}'}
        assert request["tools"][0]["function"]["parameters"] == {"type": "object", "properties": {}}

    @pytest.mark.unit
    def test_reads_tool_calls(self):
        response = from_openai_response({"choices": [{"message": {"content": None, "tool_calls": [{"id": "c1", "function": {"name": "x", "arguments": '{"a": 2}'}}]}}]})

        assert response["stopReason"] == "tool_use"
        assert response["message"]["content"] == [{"toolUse": {"toolUseId": "c1", "name": "x", "input": {"a": 2}}}]


class TestGeminiAdapter:
    @pytest.mark.unit
    def test_translates_roles_function_calls_and_thought_signatures(self):
        request = to_gemini_request("sys", HISTORY, TOOLS, 100)

        assert [content["role"] for content in request["contents"]] == ["user", "model", "user"]
        call = request["contents"][1]["parts"][1]
        assert call == {"functionCall": {"name": "get_dashboard", "args": {}}, "thoughtSignature": "sig"}
        assert request["contents"][2]["parts"][0]["functionResponse"]["name"] == "get_dashboard"
        assert request["tools"][0]["functionDeclarations"][0]["parametersJsonSchema"] == {"type": "object", "properties": {}}

    @pytest.mark.unit
    def test_reads_function_call_and_keeps_signature(self):
        response = from_gemini_response({"candidates": [{"content": {"parts": [{"functionCall": {"name": "x", "args": {}}, "thoughtSignature": "s2"}]}}]})

        tool_use = response["message"]["content"][0]["toolUse"]
        assert response["stopReason"] == "tool_use"
        assert tool_use["name"] == "x" and tool_use["thoughtSignature"] == "s2"


class TestBedrockRestAdapter:
    @pytest.mark.unit
    def test_encodes_bytes_and_drops_foreign_fields(self):
        request = to_bedrock_rest_request("sys", HISTORY, TOOLS, 100)

        assert request["messages"][0]["content"][1]["image"]["source"]["bytes"] == base64.b64encode(b"img").decode()
        assert request["messages"][1]["content"][1]["toolUse"] == {"toolUseId": "t1", "name": "get_dashboard", "input": {}}
        assert request["toolConfig"] == {"tools": TOOLS}


def tenant(provider: str, api_key: str = "", **extra) -> SimpleNamespace:
    return SimpleNamespace(
        id="t1",
        llm_provider=provider,
        llm_model=extra.get("model", ""),
        llm_region=extra.get("region", ""),
        llm_base_url=extra.get("base_url", ""),
        llm_api_key_encrypted=encrypt_secret(settings.jwt_secret, api_key) if api_key else "",
    )


class TestTenantLlmFactory:
    @pytest.mark.unit
    @pytest.mark.parametrize(
        ("provider", "api_key", "expected"),
        [
            ("anthropic", "sk-ant-123456", AnthropicLlmClient),
            ("openai", "sk-123456789", OpenAiLlmClient),
            ("gemini", "AIza123456", GeminiLlmClient),
            ("bedrock", "ABSK123456", BedrockApiKeyLlmClient),
            ("bedrock", "", BedrockLlmClient),
            ("openai", "", DisabledLlmClient),
        ],
    )
    def test_builds_the_client_for_each_provider(self, provider, api_key, expected):
        assert isinstance(get_llm_client_for_tenant(tenant(provider, api_key)), expected)

    @pytest.mark.unit
    def test_readiness_requires_key_for_api_providers(self):
        assert not is_tenant_llm_ready(tenant("gemini"))
        assert is_tenant_llm_ready(tenant("gemini", "AIza123456"))
        assert is_tenant_llm_ready(tenant("bedrock"))

    @pytest.mark.unit
    def test_api_keys_are_encrypted_at_rest(self):
        token = encrypt_secret("secret-a" * 4, "sk-real")

        assert "sk-real" not in token
        assert decrypt_secret("secret-a" * 4, token) == "sk-real"
        assert decrypt_secret("secret-b" * 4, token) is None
