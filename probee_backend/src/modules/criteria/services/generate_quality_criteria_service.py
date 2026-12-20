from collections.abc import Callable

from src.core.clients.llm_client import LlmClient
from src.modules.criteria.services.add_quality_criteria_with_model_service import AddQualityCriteriaWithModelService
from src.modules.plan_sheet.repositories.save_work_item_repository import SaveWorkItemRepository
from src.modules.plan_sheet.services.find_editable_project_service import FindEditableProjectService
from src.modules.project.repositories.list_work_items_repository import ListWorkItemsRepository
from src.shared.constants.arrange_plan_constants import NO_ASSISTANT_MESSAGE
from src.shared.schemas.criteria_proposal_schemas import QualityCriteriaResultSchema


class GenerateQualityCriteriaService:
    """Redacta con el modelo criterios de calidad para las partidas sin criterios, sin necesitar planos."""

    def __init__(
        self,
        find_editable_project_service: FindEditableProjectService,
        list_work_items_repository: ListWorkItemsRepository,
        save_work_item_repository: SaveWorkItemRepository,
        get_llm: Callable[[], LlmClient | None],
    ):
        self.find_editable_project_service = find_editable_project_service
        self.list_work_items_repository = list_work_items_repository
        self.save_work_item_repository = save_work_item_repository
        self.get_llm = get_llm

    async def execute(self, tenant_id: str, project_id: str) -> QualityCriteriaResultSchema:
        project = await self.find_editable_project_service.execute(tenant_id, project_id)
        llm = self.get_llm()
        if llm is None:
            return QualityCriteriaResultSchema(warnings=[NO_ASSISTANT_MESSAGE])

        warnings: list[str] = []
        work_items = await self.list_work_items_repository.execute(tenant_id, project_id)
        changed = await AddQualityCriteriaWithModelService(llm).execute(project.name, work_items, warnings)
        for work_item in changed:
            await self.save_work_item_repository.execute(work_item)
        return QualityCriteriaResultSchema(work_items_with_new_criteria=len(changed), used_model=True, warnings=warnings)
