from datetime import date, datetime, timezone

import pytest

from src.core.exceptions.bad_request_exception import BadRequestException
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.payment_mode_enum import PaymentMode
from src.shared.enums.result_enum import Result
from src.shared.enums.work_item_kind_enum import WorkItemKind
from src.shared.helpers.payment.allocate_work_item_amounts_helper import (
    BudgetChapterCost,
    allocate_work_item_amounts,
)
from src.shared.helpers.payment.build_payment_statement_lines_helper import build_payment_statement_lines
from src.shared.helpers.payment.calculate_payment_statement_totals_helper import (
    ContractFigures,
    calculate_payment_statement_totals,
)
from src.shared.helpers.payment.calculate_verified_progress_helper import calculate_verified_progress
from src.shared.helpers.payment.describe_contract_warnings_helper import describe_contract_warnings
from src.shared.helpers.payment.resolve_evidence_progress_helper import resolve_evidence_progress
from src.shared.helpers.rules.tests.rules_support import build_evidence, build_photo
from src.shared.schemas.work_item_schema import WorkItemSchema

CUTOFF = date(2027, 12, 15)


def build_item(
    work_item_id: str,
    edt_code: str | None,
    weight_bp: int,
    declared_pct: float | None = None,
    kind: WorkItemKind = WorkItemKind.PAYMENT,
) -> WorkItemSchema:
    return WorkItemSchema(
        id=work_item_id,
        name=f"Partida {work_item_id}",
        weight_bp=weight_bp,
        planned_date=date(2027, 6, 1),
        criteria=[],
        edt_code=edt_code,
        declared_pct=declared_pct,
        kind=kind,
    )


def verified(
    evidence_id: str,
    work_item_id: str,
    reviewed_on: date,
    result: Result = Result.COMPLIES,
    progress_pct: float | None = None,
    captured_day: int = 1,
    status: EvidenceStatus = EvidenceStatus.VERIFIED,
):
    captured_at = datetime(2027, 1, captured_day, 12, tzinfo=timezone.utc)
    evidence = build_evidence(
        evidence_id,
        work_item_id,
        status=status,
        result=result,
        photos=[build_photo(photo_hash=evidence_id, captured_at=captured_at)],
        reviewed_at=datetime(reviewed_on.year, reviewed_on.month, reviewed_on.day, 15, tzinfo=timezone.utc),
    )
    return evidence.model_copy(update={"progress_pct": progress_pct})


class TestAllocateWorkItemAmounts:
    def test_splits_each_chapter_cost_by_weight_in_cents_that_add_up(self):
        items = [
            build_item("P1", "3.1", 1000),
            build_item("P2", "3.2", 2000),
            build_item("P3", "4.1", 500),
            build_item("H1", "9.1", 0, kind=WorkItemKind.CONTROL),
        ]
        chapters = [BudgetChapterCost("3", "OBRA GRUESA", 100.0), BudgetChapterCost("4", "TERMINACIONES", 10.01)]

        result = allocate_work_item_amounts(items, chapters)

        assert result.amounts == {"P1": 33.33, "P2": 66.67, "P3": 10.01}
        assert result.warnings == []

    def test_warns_about_chapters_without_work_items(self):
        result = allocate_work_item_amounts(
            [build_item("P1", "3.1", 10_000)],
            [BudgetChapterCost("3", "OBRA GRUESA", 50.0), BudgetChapterCost("8", "OBRAS EXTERIORES", 9.0)],
        )

        assert result.amounts == {"P1": 50.0}
        assert result.warnings == [
            "El capítulo 8 OBRAS EXTERIORES no tiene partidas: su costo no entra en el estado de pago"
        ]

    def test_spreads_the_whole_direct_cost_by_weight_when_a_code_does_not_match(self):
        result = allocate_work_item_amounts(
            [build_item("P1", None, 7500), build_item("P2", "3.1", 2500)],
            [BudgetChapterCost("3", "OBRA GRUESA", 80.0), BudgetChapterCost("4", "TERMINACIONES", 20.0)],
        )

        assert result.amounts == {"P1": 75.0, "P2": 25.0}
        assert len(result.warnings) == 1

    def test_returns_nothing_without_budget(self):
        assert allocate_work_item_amounts([build_item("P1", "3.1", 10_000)], []).amounts == {}


class TestCalculateVerifiedProgress:
    def test_milestone_pays_in_full_when_the_current_evidence_complies(self):
        progress = calculate_verified_progress(
            [verified("E1", "P1", date(2027, 12, 1))], CUTOFF, PaymentMode.MILESTONE
        )

        assert (progress.pct, progress.evidence_ids) == (100.0, ["E1"])

    def test_ignores_evidences_verified_after_the_cutoff_or_still_pending(self):
        evidences = [
            verified("E1", "P1", date(2027, 12, 20)),
            verified("E2", "P1", date(2027, 12, 1), status=EvidenceStatus.PENDING),
        ]

        assert calculate_verified_progress(evidences, CUTOFF, PaymentMode.MILESTONE).pct == 0.0

    def test_milestone_pays_nothing_when_the_latest_verified_evidence_is_observed(self):
        evidences = [
            verified("E1", "P1", date(2027, 11, 1), captured_day=1),
            verified("E2", "P1", date(2027, 11, 5), result=Result.OBSERVED, captured_day=5),
        ]

        assert calculate_verified_progress(evidences, CUTOFF, PaymentMode.MILESTONE).pct == 0.0

    def test_partial_pays_the_latest_complying_percentage(self):
        evidences = [
            verified("E1", "P1", date(2027, 10, 1), progress_pct=40, captured_day=1),
            verified("E2", "P1", date(2027, 11, 1), progress_pct=70, captured_day=9),
            verified("E3", "P1", date(2027, 11, 2), result=Result.OBSERVED, progress_pct=90, captured_day=10),
        ]

        progress = calculate_verified_progress(evidences, CUTOFF, PaymentMode.PARTIAL)

        assert (progress.pct, progress.evidence_ids) == (70.0, ["E2"])

    def test_partial_without_a_percentage_counts_as_complete(self):
        progress = calculate_verified_progress(
            [verified("E1", "P1", date(2027, 10, 1))], CUTOFF, PaymentMode.PARTIAL
        )

        assert progress.pct == 100.0


class TestBuildPaymentStatementLines:
    def test_pays_the_verified_amount_minus_the_previous_statement(self):
        items = [build_item("P2", "3.10", 5000, declared_pct=100), build_item("P1", "3.2", 5000, declared_pct=60)]
        evidences = [
            verified("E1", "P1", date(2027, 12, 1), progress_pct=50),
            verified("E2", "P2", date(2027, 12, 2), progress_pct=100),
        ]

        lines = build_payment_statement_lines(
            items,
            {"P1": 200.0, "P2": 300.0},
            evidences,
            CUTOFF,
            PaymentMode.PARTIAL,
            {"P2": 120.0},
        )

        assert [line.work_item_id for line in lines] == ["P1", "P2"]
        first, second = lines
        assert (first.verified_pct, first.accumulated_amount, first.period_amount, first.pending_amount) == (
            50.0,
            100.0,
            100.0,
            20.0,
        )
        assert (second.accumulated_amount, second.previous_amount, second.period_amount) == (300.0, 120.0, 180.0)
        assert second.evidence_ids == ["E2"]

    def test_skips_work_items_without_an_amount(self):
        lines = build_payment_statement_lines(
            [build_item("H1", "9.1", 0, kind=WorkItemKind.CONTROL)],
            {},
            [],
            CUTOFF,
            PaymentMode.MILESTONE,
            {},
        )

        assert lines == []


class TestCalculatePaymentStatementTotals:
    def test_adds_overhead_profit_retention_and_vat_over_the_period(self):
        lines = build_payment_statement_lines(
            [build_item("P1", "3.1", 5000, declared_pct=100), build_item("P2", "3.2", 5000, declared_pct=50)],
            {"P1": 1000.0, "P2": 1000.0},
            [verified("E1", "P1", date(2027, 12, 1))],
            CUTOFF,
            PaymentMode.MILESTONE,
            {},
        )

        totals = calculate_payment_statement_totals(
            lines,
            ContractFigures(overhead_pct=13, profit_pct=7, retention_pct=5, vat_pct=19, currency="UF", uf_value=40000),
        )

        assert totals.contracted_direct_cost == 2000.0
        assert totals.declared_direct_cost == 1500.0
        assert totals.verified_direct_cost == 1000.0
        assert totals.pending_direct_cost == 500.0
        assert (totals.overhead, totals.profit, totals.net) == (130.0, 70.0, 1200.0)
        assert (totals.retention, totals.vat, totals.total_to_pay) == (60.0, 228.0, 1368.0)
        assert (totals.verified_pct, totals.declared_pct) == (50.0, 75.0)
        assert totals.total_to_pay_clp == 54_720_000

    def test_shows_no_pesos_without_a_uf_value(self):
        totals = calculate_payment_statement_totals([], ContractFigures(currency="UF"))

        assert totals.total_to_pay == 0.0
        assert totals.total_to_pay_clp is None


class TestDescribeContractWarnings:
    def test_lists_the_missing_contract_figures(self):
        warnings = describe_contract_warnings(ContractFigures(overhead_pct=13, profit_pct=7, vat_pct=19, currency="UF"))

        assert warnings == [
            "El contrato no indica retención: se calculan en 0 %",
            "El contrato no indica el valor de la UF: el total no se muestra en pesos",
        ]


class TestResolveEvidenceProgress:
    def test_drops_the_percentage_in_milestone_projects(self):
        assert resolve_evidence_progress("hito", 40, Result.COMPLIES) is None

    def test_requires_a_percentage_when_a_partial_project_evidence_complies(self):
        assert resolve_evidence_progress("parcial", 37.456, Result.COMPLIES) == 37.46

        with pytest.raises(BadRequestException):
            resolve_evidence_progress("parcial", None, Result.COMPLIES)

        with pytest.raises(BadRequestException):
            resolve_evidence_progress("parcial", 0, Result.OBSERVED)

    def test_the_percentage_is_optional_when_the_evidence_does_not_comply(self):
        assert resolve_evidence_progress("parcial", None, Result.NOT_EXECUTED) is None
