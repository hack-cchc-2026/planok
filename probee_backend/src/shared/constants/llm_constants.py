from src.shared.enums.llm_provider_enum import LlmProvider

# Modelos sugeridos. Se pueden cambiar en el backoffice: los nombres de modelo cambian seguido.
DEFAULT_MODELS: dict[LlmProvider, str] = {
    LlmProvider.BEDROCK: "us.anthropic.claude-sonnet-4-6",
    LlmProvider.ANTHROPIC: "claude-sonnet-4-6",
    LlmProvider.OPENAI: "gpt-5-mini",
    LlmProvider.GEMINI: "gemini-3-flash-preview",
}

PROVIDER_LABELS: dict[LlmProvider, str] = {
    LlmProvider.PLATFORM: "Predeterminado de la plataforma",
    LlmProvider.BEDROCK: "Amazon Bedrock",
    LlmProvider.ANTHROPIC: "Anthropic (Claude)",
    LlmProvider.OPENAI: "OpenAI o compatible",
    LlmProvider.GEMINI: "Google Gemini",
}

# Bedrock puede usar el rol de IAM del servidor; los demás requieren clave de API.
API_KEY_REQUIRED = frozenset({LlmProvider.ANTHROPIC, LlmProvider.OPENAI, LlmProvider.GEMINI})
MAX_MODEL_LENGTH = 120
MAX_API_KEY_LENGTH = 400
