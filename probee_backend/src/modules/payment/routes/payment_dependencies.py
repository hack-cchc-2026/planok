"""Arma los servicios de estados de pago con la sesión de la petición."""

from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.evidence.repositories.list_evidences_repository import ListEvidencesRepository
from src.modules.payment.repositories.find_payment_statement_repository import FindPaymentStatementRepository
from src.modules.payment.repositories.list_budget_chapters_repository import ListBudgetChaptersRepository
from src.modules.payment.services.calculate_payment_statement_service import CalculatePaymentStatementService
from src.modules.payment.services.find_payment_project_service import FindPaymentProjectService
from src.modules.payment.services.payment_statement_context import LoadPaymentStatementService
from src.modules.project.repositories.find_project_repository import FindProjectRepository
from src.modules.project.repositories.list_work_items_repository import ListWorkItemsRepository


def payment_project(session: AsyncSession) -> FindPaymentProjectService:
    return FindPaymentProjectService(FindProjectRepository(session))


def payment_statement_loader(session: AsyncSession) -> LoadPaymentStatementService:
    return LoadPaymentStatementService(payment_project(session), FindPaymentStatementRepository(session))


def payment_calculator(session: AsyncSession) -> CalculatePaymentStatementService:
    return CalculatePaymentStatementService(
        ListBudgetChaptersRepository(session),
        ListWorkItemsRepository(session),
        ListEvidencesRepository(session),
    )
