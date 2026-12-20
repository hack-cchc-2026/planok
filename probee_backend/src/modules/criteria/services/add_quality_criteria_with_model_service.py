from src.core.clients.llm_client import LlmClient, LlmUnavailableError
from src.modules.project.models.work_item_model import WorkItem
from src.shared.constants.arrange_plan_constants import (
    AI_CRITERIA_SOURCE,
    MAX_ARRANGE_MODEL_TOKENS,
    MODEL_BATCH_SIZE,
    MODEL_FAILED_MESSAGE,
)
from src.shared.enums.work_item_kind_enum import WorkItemKind
from src.shared.helpers.criteria.quality_criteria_model_prompt_helper import (
    SYSTEM_PROMPT,
    build_quality_criteria_request,
    parse_quality_criteria_reply,
)


class AddQualityCriteriaWithModelService:
    """Pide al modelo de la organización criterios de calidad para las partidas de pago que no tienen ninguno.

    Cambia las partidas en memoria y devuelve las que cambió: quien llama las guarda. Cada criterio queda con el
    origen «Sugerido por IA». La respuesta se valida contra las partidas que se mandaron.
    """

    def __init__(self, llm: LlmClient):
        self.llm = llm

    async def execute(self, project_name: str | None, work_items: list[WorkItem], warnings: list[str]) -> list[WorkItem]:
        targets = [item for item in work_items if item.kind == WorkItemKind.PAYMENT.value and not item.criteria]
        changed: list[WorkItem] = []
        for start in range(0, len(targets), MODEL_BATCH_SIZE):
            batch = targets[start : start + MODEL_BATCH_SIZE]
            request = build_quality_criteria_request(
                project_name, [{"id": item.id, "name": item.name, "chapter": item.chapter} for item in batch]
            )
            try:
                response = await self.llm.converse(
                    SYSTEM_PROMPT, [{"role": "user", "content": [{"text": request}]}], [], MAX_ARRANGE_MODEL_TOKENS
                )
            except LlmUnavailableError as error:
                message = MODEL_FAILED_MESSAGE.format(error=error.message)
                if message not in warnings:
                    warnings.append(message)
                continue
            reply = "".join(block.get("text", "") for block in response.get("message", {}).get("content", []))
            criteria = parse_quality_criteria_reply(reply, {item.id for item in batch}) or {}
            for item in batch:
                if item.id in criteria:
                    item.criteria = criteria[item.id]
                    item.criteria_sources = {text: AI_CRITERIA_SOURCE for text in criteria[item.id]}
                    changed.append(item)
        return changed
