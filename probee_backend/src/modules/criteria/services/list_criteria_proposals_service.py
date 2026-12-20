from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.criteria.repositories.list_criteria_proposals_repository import ListCriteriaProposalsRepository
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.enums.criteria_proposal_status_enum import CriteriaProposalStatus
from src.shared.enums.criterion_discipline_enum import CriterionDiscipline
from src.shared.helpers.criteria.build_criteria_proposal_schema_helper import build_criteria_proposal_schema
from src.shared.schemas.criteria_proposal_schemas import CriteriaProposalSchema


class ListCriteriaProposalsService:
    """Propuestas de criterios del proyecto, por piso y partida, con filtros por piso, disciplina y estado."""

    def __init__(
        self,
        find_project_repository: FindProjectRepository,
        list_criteria_proposals_repository: ListCriteriaProposalsRepository,
    ):
        self.find_project_repository = find_project_repository
        self.list_criteria_proposals_repository = list_criteria_proposals_repository

    async def execute(
        self,
        tenant_id: str,
        project_id: str,
        level: int | None = None,
        discipline: CriterionDiscipline | None = None,
        status: CriteriaProposalStatus | None = None,
    ) -> list[CriteriaProposalSchema]:
        if await self.find_project_repository.execute(tenant_id, project_id) is None:
            raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)
        found = await self.list_criteria_proposals_repository.execute(
            tenant_id,
            project_id,
            level=level,
            discipline=discipline.value if discipline else None,
            status=status.value if status else None,
        )
        return [build_criteria_proposal_schema(proposal, work_item) for proposal, work_item in found]
