"""Arma los servicios de criterios con la sesión de la petición."""

from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.criteria.repositories.list_criteria_proposals_repository import ListCriteriaProposalsRepository
from src.modules.criteria.repositories.save_criteria_changes_repository import SaveCriteriaChangesRepository
from src.modules.criteria.services.review_criteria_proposals_service import ReviewCriteriaProposalsService
from src.modules.criteria.services.update_criteria_proposal_service import UpdateCriteriaProposalService
from src.modules.plan_sheet.routes.plan_sheet_dependencies import editable_project


def review_service(session: AsyncSession) -> ReviewCriteriaProposalsService:
    return ReviewCriteriaProposalsService(
        editable_project(session), ListCriteriaProposalsRepository(session), SaveCriteriaChangesRepository(session)
    )


def update_service(session: AsyncSession) -> UpdateCriteriaProposalService:
    return UpdateCriteriaProposalService(
        editable_project(session), ListCriteriaProposalsRepository(session), SaveCriteriaChangesRepository(session)
    )
