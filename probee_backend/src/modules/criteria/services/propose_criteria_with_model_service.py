import logging

from src.core.clients.llm_client import LlmClient, LlmUnavailableError
from src.shared.constants.criteria_constants import MAX_MODEL_TOKENS, MODEL_FAILED_MESSAGE, MODEL_UNREADABLE_MESSAGE
from src.shared.helpers.criteria.criteria_model_prompt_helper import SYSTEM_PROMPT, build_criteria_request, parse_criteria_reply
from src.shared.helpers.criteria.criterion_draft import CriterionDraft

logger = logging.getLogger(__name__)


class ProposeCriteriaWithModelService:
    """Pide al modelo de la organización criterios para las partidas dadas. Valida el JSON con Pydantic."""

    def __init__(self, llm: LlmClient):
        self.llm = llm

    async def execute(
        self,
        drawings: list[str],
        work_items: list[dict],
        notes: str | None,
    ) -> tuple[list[CriterionDraft], str | None]:
        """Devuelve (criterios, advertencia). Si el modelo falla, no hay criterios y la advertencia lo dice."""
        messages = [{"role": "user", "content": [{"text": build_criteria_request(drawings, work_items, notes)}]}]
        try:
            response = await self.llm.converse(SYSTEM_PROMPT, messages, [], MAX_MODEL_TOKENS)
        except LlmUnavailableError as error:
            return [], MODEL_FAILED_MESSAGE.format(error=error.message)

        text = "".join(block.get("text", "") for block in response.get("message", {}).get("content", []))
        drafts = parse_criteria_reply(text)
        if drafts is None:
            logger.warning("Criteria reply without valid JSON")
            return [], MODEL_UNREADABLE_MESSAGE
        return drafts, None
