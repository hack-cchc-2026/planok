from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.criteria.repositories.list_criteria_proposals_repository import ListCriteriaProposalsRepository
from src.modules.criteria.repositories.save_criteria_changes_repository import SaveCriteriaChangesRepository
from src.modules.plan_sheet.services.find_editable_project_service import FindEditableProjectService
from src.shared.constants.criteria_constants import PROPOSAL_NOT_EDITABLE_MESSAGE, PROPOSAL_NOT_FOUND_MESSAGE
from src.shared.enums.criteria_proposal_status_enum import CriteriaProposalStatus
from src.shared.helpers.criteria.build_criteria_proposal_schema_helper import build_criteria_proposal_schema
from src.shared.schemas.criteria_proposal_schemas import CriteriaProposalSchema, UpdateCriteriaProposalSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


class UpdateCriteriaProposalService:
    """Corrige el texto de un criterio propuesto antes de aceptarlo."""

    def __init__(
        self,
        find_editable_project_service: FindEditableProjectService,
        list_criteria_proposals_repository: ListCriteriaProposalsRepository,
        save_criteria_changes_repository: SaveCriteriaChangesRepository,
    ):
        self.find_editable_project_service = find_editable_project_service
        self.list_criteria_proposals_repository = list_criteria_proposals_repository
        self.save_criteria_changes_repository = save_criteria_changes_repository

    async def execute(
        self,
        principal: TenantPrincipalSchema,
        project_id: str,
        proposal_id: str,
        request: UpdateCriteriaProposalSchema,
    ) -> CriteriaProposalSchema:
        await self.find_editable_project_service.execute(principal.tenant_id, project_id)
        found = await self.list_criteria_proposals_repository.execute(principal.tenant_id, project_id, ids=[proposal_id])
        if not found:
            raise NotFoundException(PROPOSAL_NOT_FOUND_MESSAGE)
        proposal, work_item = found[0]
        if proposal.status != CriteriaProposalStatus.PROPOSED.value:
            raise ConflictException(PROPOSAL_NOT_EDITABLE_MESSAGE)
        proposal.text = request.text.strip()
        await self.save_criteria_changes_repository.execute([proposal])
        return build_criteria_proposal_schema(proposal, work_item)
