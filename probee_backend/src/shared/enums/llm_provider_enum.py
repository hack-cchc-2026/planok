from enum import StrEnum


class LlmProvider(StrEnum):
    PLATFORM = "platform"
    BEDROCK = "bedrock"
    ANTHROPIC = "anthropic"
    OPENAI = "openai"
    GEMINI = "gemini"
