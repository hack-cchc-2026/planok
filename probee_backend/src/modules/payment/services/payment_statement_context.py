from dataclasses import dataclass

from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.payment.models.payment_statement_model import PaymentStatement
from src.modules.payment.repositories.find_payment_statement_repository import FindPaymentStatementRepository
from src.modules.payment.services.find_payment_project_service import FindPaymentProjectService
from src.modules.project.models.project_model import Project
from src.shared.constants.payment_constants import PAYMENT_STATEMENT_NOT_FOUND_MESSAGE
from src.shared.enums.payment_statement_status_enum import PaymentStatementStatus
from src.shared.helpers.project.build_project_schema_helper import build_project_schema
from src.shared.schemas.project_schema import ProjectSchema

# El mandante devuelve un estado observado a la constructora: puede corregirlo y enviarlo de nuevo.
EDITABLE_STATUSES = {PaymentStatementStatus.DRAFT.value, PaymentStatementStatus.OBSERVED.value}


@dataclass
class PaymentStatementContext:
    project: Project
    # Se lee antes de guardar: el commit vence los datos cargados del proyecto.
    project_info: ProjectSchema
    statement: PaymentStatement


class LoadPaymentStatementService:
    """El estado de pago `number` del proyecto, con el proyecto. Para cambiarlo, el proyecto no puede
    estar archivado y el estado debe tener uno de los estados permitidos (si no, 409)."""

    def __init__(
        self,
        find_payment_project_service: FindPaymentProjectService,
        find_payment_statement_repository: FindPaymentStatementRepository,
    ):
        self.find_payment_project_service = find_payment_project_service
        self.find_payment_statement_repository = find_payment_statement_repository

    async def execute(
        self,
        tenant_id: str,
        project_id: str,
        number: int,
        allowed_statuses: set[str] | None = None,
        conflict_message: str = "",
    ) -> PaymentStatementContext:
        project = await self.find_payment_project_service.execute(
            tenant_id, project_id, for_change=allowed_statuses is not None
        )
        project_info = build_project_schema(project)
        statement = await self.find_payment_statement_repository.execute(tenant_id, project_id, number)
        if statement is None:
            raise NotFoundException(PAYMENT_STATEMENT_NOT_FOUND_MESSAGE)
        if allowed_statuses is not None and statement.status not in allowed_statuses:
            raise ConflictException(conflict_message)
        return PaymentStatementContext(project, project_info, statement)
