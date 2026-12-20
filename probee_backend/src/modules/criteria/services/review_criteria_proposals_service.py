from datetime import datetime

from src.modules.criteria.repositories.list_criteria_proposals_repository import ListCriteriaProposalsRepository
from src.modules.criteria.repositories.save_criteria_changes_repository import SaveCriteriaChangesRepository
from src.modules.plan_sheet.services.find_editable_project_service import FindEditableProjectService
from src.shared.enums.criteria_proposal_status_enum import CriteriaProposalStatus
from src.shared.helpers.criteria.assign_criteria_helper import criterion_key
from src.shared.helpers.criteria.build_criteria_proposal_schema_helper import build_criteria_proposal_schema
from src.shared.schemas.criteria_proposal_schemas import ReviewCriteriaResultSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

ACCEPTABLE = {CriteriaProposalStatus.PROPOSED.value, CriteriaProposalStatus.DISCARDED.value}


class ReviewCriteriaProposalsService:
    """Acepta o descarta propuestas, una o en lote.

    Al aceptar, el texto se agrega a los criterios de la partida si no lo tiene (sin duplicar), con su origen.
    Un criterio descartado se puede aceptar después; uno aceptado ya no se descarta desde aquí.
    """

    def __init__(
        self,
        find_editable_project_service: FindEditableProjectService,
        list_criteria_proposals_repository: ListCriteriaProposalsRepository,
        save_criteria_changes_repository: SaveCriteriaChangesRepository,
    ):
        self.find_editable_project_service = find_editable_project_service
        self.list_criteria_proposals_repository = list_criteria_proposals_repository
        self.save_criteria_changes_repository = save_criteria_changes_repository

    async def _review(
        self,
        principal: TenantPrincipalSchema,
        project_id: str,
        ids: list[str],
        accept: bool,
        now: datetime,
    ) -> ReviewCriteriaResultSchema:
        await self.find_editable_project_service.execute(principal.tenant_id, project_id)
        unique_ids = list(dict.fromkeys(ids))
        found = await self.list_criteria_proposals_repository.execute(principal.tenant_id, project_id, ids=unique_ids)
        allowed = ACCEPTABLE if accept else {CriteriaProposalStatus.PROPOSED.value}
        changed = [(proposal, work_item) for proposal, work_item in found if proposal.status in allowed]

        for proposal, work_item in changed:
            proposal.status = (CriteriaProposalStatus.ACCEPTED if accept else CriteriaProposalStatus.DISCARDED).value
            proposal.reviewed_at = now
            proposal.reviewed_by = principal.name
            if accept and criterion_key(proposal.text) not in {criterion_key(text) for text in work_item.criteria}:
                # Listas y diccionarios nuevos: JSONB solo se guarda si cambia la referencia.
                work_item.criteria = [*work_item.criteria, proposal.text]
                work_item.criteria_sources = {**(work_item.criteria_sources or {}), proposal.text: proposal.source_ref}

        if changed:
            entities = [proposal for proposal, _ in changed] + list({id(item): item for _, item in changed}.values())
            await self.save_criteria_changes_repository.execute(entities)
        return ReviewCriteriaResultSchema(
            proposals=[build_criteria_proposal_schema(proposal, work_item) for proposal, work_item in changed],
            skipped=len(unique_ids) - len(changed),
        )

    async def accept(self, principal, project_id: str, ids: list[str], now: datetime) -> ReviewCriteriaResultSchema:
        return await self._review(principal, project_id, ids, True, now)

    async def discard(self, principal, project_id: str, ids: list[str], now: datetime) -> ReviewCriteriaResultSchema:
        return await self._review(principal, project_id, ids, False, now)
