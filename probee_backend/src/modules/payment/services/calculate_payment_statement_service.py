from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from src.core.exceptions.bad_request_exception import BadRequestException
from src.modules.evidence.repositories.list_evidences_repository import ListEvidencesRepository
from src.modules.payment.repositories.list_budget_chapters_repository import ListBudgetChaptersRepository
from src.modules.project.models.project_model import Project
from src.modules.project.repositories.list_work_items_repository import ListWorkItemsRepository
from src.shared.constants.payment_constants import (
    MISSING_DECLARED_PROGRESS_MESSAGE,
    NO_BUDGET_MESSAGE,
    NO_PAYABLE_WORK_ITEMS_MESSAGE,
)
from src.shared.enums.payment_mode_enum import PaymentMode
from src.shared.helpers.payment.allocate_work_item_amounts_helper import allocate_work_item_amounts
from src.shared.helpers.payment.build_payment_statement_lines_helper import build_payment_statement_lines
from src.shared.helpers.payment.calculate_payment_statement_totals_helper import (
    ContractFigures,
    calculate_payment_statement_totals,
    convert_totals_to_clp,
)
from src.shared.helpers.payment.describe_contract_warnings_helper import describe_contract_warnings
from src.shared.helpers.payment.money_helper import to_decimal
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.payment_statement_schemas import (
    PaymentStatementClpTotalsSchema,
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
    totals_clp: PaymentStatementClpTotalsSchema | None
    warnings: list[str]


def contract_figures(project: Project) -> ContractFigures:
    return ContractFigures(
        overhead_pct=to_decimal(project.overhead_pct),
        profit_pct=to_decimal(project.profit_pct),
        retention_pct=to_decimal(project.retention_pct),
        vat_pct=to_decimal(project.vat_pct),
        currency=project.currency,
        uf_value=to_decimal(project.uf_value) if project.uf_value else None,
    )


def recalculate_totals(
    lines: list[PaymentStatementLineSchema],
    contract: ContractFigures,
) -> tuple[PaymentStatementTotalsSchema, PaymentStatementClpTotalsSchema | None]:
    totals = calculate_payment_statement_totals(lines, contract)
    return totals, convert_totals_to_clp(totals, contract)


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
        previous_amounts: dict[str, Decimal],
        declared_overrides: dict[str, Decimal | None] | None = None,
    ) -> CalculatedStatement:
        chapters = await self.list_budget_chapters_repository.execute(project.tenant_id, project.id)
        direct_cost = sum((to_decimal(chapter.direct_cost) for chapter in chapters), Decimal(0))
        if direct_cost <= 0:
            raise BadRequestException(NO_BUDGET_MESSAGE)

        work_item_models = await self.list_work_items_repository.execute(project.tenant_id, project.id)
        work_items = [WorkItemSchema.model_validate(model) for model in work_item_models]
        amounts = allocate_work_item_amounts(work_items, direct_cost)
        if not amounts:
            raise BadRequestException(NO_PAYABLE_WORK_ITEMS_MESSAGE)

        evidence_models = await self.list_evidences_repository.execute(project.tenant_id, project.id)
        evidences = [EvidenceSchema.model_validate(model) for model in evidence_models]
        payment_mode = PaymentMode(project.payment_mode)
        lines = build_payment_statement_lines(
            work_items, amounts, evidences, cutoff_date, payment_mode, previous_amounts, declared_overrides
        )
        contract = contract_figures(project)
        totals, totals_clp = recalculate_totals(lines, contract)
        warnings = describe_contract_warnings(contract)
        missing_declared = sum(1 for line in lines if line.declared_pct is None)
        if missing_declared:
            warnings.append(MISSING_DECLARED_PROGRESS_MESSAGE.format(count=missing_declared))
        return CalculatedStatement(payment_mode, contract, lines, totals, totals_clp, warnings)
