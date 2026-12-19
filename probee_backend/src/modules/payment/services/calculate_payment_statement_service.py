from dataclasses import dataclass
from datetime import date

from src.core.exceptions.conflict_exception import ConflictException
from src.modules.evidence.repositories.list_evidences_repository import (
    ListEvidencesRepository,
)
from src.modules.payment.models.payment_statement_model import PaymentStatement
from src.modules.payment.repositories.list_budget_chapters_repository import (
    ListBudgetChaptersRepository,
)
from src.modules.project.models.project_model import Project
from src.modules.project.repositories.list_work_items_repository import (
    ListWorkItemsRepository,
)
from src.shared.constants.payment_constants import (
    MISSING_DECLARED_PROGRESS_MESSAGE,
    NO_BUDGET_MESSAGE,
    NO_PAYABLE_WORK_ITEMS_MESSAGE,
)
from src.shared.enums.payment_mode_enum import PaymentMode
from src.shared.helpers.payment.allocate_work_item_amounts_helper import (
    BudgetChapterCost,
    allocate_work_item_amounts,
)
from src.shared.helpers.payment.build_payment_statement_lines_helper import (
    build_payment_statement_lines,
)
from src.shared.helpers.payment.calculate_payment_statement_totals_helper import (
    ContractFigures,
    calculate_payment_statement_totals,
)
from src.shared.helpers.payment.describe_contract_warnings_helper import (
    describe_contract_warnings,
)
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.payment_statement_schemas import (
    PaymentStatementLineSchema,
    PaymentStatementTotalsSchema,
)
from src.shared.schemas.work_item_schema import WorkItemSchema


@dataclass
class CalculatedStatement:
    payment_mode: PaymentMode
    contract: ContractFigures
    lines: list[PaymentStatementLineSchema]
    totals: PaymentStatementTotalsSchema
    warnings: list[str]


def contract_figures(project: Project) -> ContractFigures:
    return ContractFigures(
        overhead_pct=project.overhead_pct or 0.0,
        profit_pct=project.profit_pct or 0.0,
        retention_pct=project.retention_pct or 0.0,
        vat_pct=project.vat_pct or 0.0,
        currency=project.currency,
        uf_value=project.uf_value,
    )


class CalculatePaymentStatementService:
    """Calcula las líneas y los totales de un estado de pago a una fecha de corte (no guarda nada)."""

    def __init__(
        self,
        list_budget_chapters_repository: ListBudgetChaptersRepository,
        list_work_items_repository: ListWorkItemsRepository,
        list_evidences_repository: ListEvidencesRepository,
    ):
        self.list_budget_chapters_repository = list_budget_chapters_repository
        self.list_work_items_repository = list_work_items_repository
        self.list_evidences_repository = list_evidences_repository

    async def execute(
        self,
        project: Project,
        cutoff_date: date,
        previous: PaymentStatement | None,
    ) -> CalculatedStatement:
        chapters = await self.list_budget_chapters_repository.execute(project.tenant_id, project.id)
        if not chapters:
            raise ConflictException(NO_BUDGET_MESSAGE)

        work_item_models = await self.list_work_items_repository.execute(project.tenant_id, project.id)
        work_items = [WorkItemSchema.model_validate(model) for model in work_item_models]
        allocation = allocate_work_item_amounts(
            work_items,
            [BudgetChapterCost(chapter.code, chapter.name, chapter.direct_cost) for chapter in chapters],
        )
        if not allocation.amounts:
            raise ConflictException(NO_PAYABLE_WORK_ITEMS_MESSAGE)

        evidence_models = await self.list_evidences_repository.execute(project.tenant_id, project.id)
        evidences = [EvidenceSchema.model_validate(model) for model in evidence_models]
        previous_accumulated = (
            {line.work_item_id: line.accumulated_amount for line in previous.lines} if previous else {}
        )
        payment_mode = PaymentMode(project.payment_mode)
        lines = build_payment_statement_lines(
            work_items,
            allocation.amounts,
            evidences,
            cutoff_date,
            payment_mode,
            previous_accumulated,
        )
        contract = contract_figures(project)

        warnings = [*allocation.warnings, *describe_contract_warnings(contract)]
        missing_declared = sum(1 for line in lines if line.declared_pct is None)
        if missing_declared:
            warnings.append(MISSING_DECLARED_PROGRESS_MESSAGE.format(count=missing_declared))

        return CalculatedStatement(
            payment_mode=payment_mode,
            contract=contract,
            lines=lines,
            totals=calculate_payment_statement_totals(lines, contract),
            warnings=warnings,
        )
