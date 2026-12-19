import asyncio
import logging
from typing import Protocol

from src.core.config import settings

logger = logging.getLogger(__name__)


class LlmUnavailableError(Exception):
    """Falla del modelo. `message` ya es legible para la persona; `code` y `detail` sirven para diagnosticar."""

    def __init__(self, message: str, code: str = "unknown", detail: str = ""):
        self.message = message
        self.code = code
        self.detail = detail
        super().__init__(message)


class LlmClient(Protocol):
    async def converse(self, system: str, messages: list[dict], tools: list[dict], max_tokens: int) -> dict:
        """Devuelve {"message": {...}, "stopReason": str, "usage": {...}} con el formato de Bedrock Converse."""
        ...


class BedrockLlmClient:
    def __init__(self, model_id: str, region: str):
        import boto3
        from botocore.config import Config

        self.model_id = model_id
        self.client = boto3.client(
            "bedrock-runtime",
            region_name=region,
            config=Config(retries={"max_attempts": 4, "mode": "adaptive"}, read_timeout=120),
        )

    async def converse(self, system: str, messages: list[dict], tools: list[dict], max_tokens: int) -> dict:
        from botocore.exceptions import BotoCoreError, ClientError

        # Si la conversación viene de otro proveedor, se quitan campos que Bedrock no acepta.
        clean_messages = [
            {
                "role": message["role"],
                "content": [
                    {"toolUse": {key: block["toolUse"][key] for key in ("toolUseId", "name", "input")}}
                    if "toolUse" in block
                    else block
                    for block in message["content"]
                ],
            }
            for message in messages
        ]
        request = {
            "modelId": self.model_id,
            "system": [{"text": system}],
            "messages": clean_messages,
            # maxTokens explícito: sin él se reserva el máximo del modelo en la cuota.
            "inferenceConfig": {"maxTokens": max_tokens, "temperature": 0.2},
        }
        if tools:
            request["toolConfig"] = {"tools": tools}
        try:
            response = await asyncio.to_thread(self.client.converse, **request)
        except ClientError as error:
            from src.core.clients.llm_errors import classify_bedrock_client_error

            details = error.response.get("Error", {})
            logger.error("Bedrock converse failed: code=%s", details.get("Code", ""))
            raise classify_bedrock_client_error(self.model_id, details.get("Code", ""), details.get("Message", "")) from error
        except BotoCoreError as error:
            from src.core.clients.llm_errors import classify_bedrock_transport_error

            logger.error("Bedrock converse failed: error_type=%s", type(error).__name__)
            raise classify_bedrock_transport_error(self.model_id, error) from error
        return {
            "message": response["output"]["message"],
            "stopReason": response.get("stopReason", "end_turn"),
            "usage": response.get("usage", {}),
        }


class DisabledLlmClient:
    async def converse(self, system: str, messages: list[dict], tools: list[dict], max_tokens: int) -> dict:
        raise LlmUnavailableError(
            "El asistente no tiene un modelo configurado. Un administrador debe elegir proveedor, modelo y clave en el backoffice.",
            code="not_configured",
        )


_llm_client: LlmClient | None = None


def get_llm_client() -> LlmClient:
    global _llm_client
    if _llm_client is None:
        if settings.assistant_provider == "bedrock":
            _llm_client = BedrockLlmClient(settings.bedrock_model_id, settings.aws_region)
        else:
            _llm_client = DisabledLlmClient()
    return _llm_client


def set_llm_client(client: LlmClient | None) -> None:
    """Permite reemplazar el modelo en pruebas."""
    global _llm_client
    _llm_client = client
