from datetime import date, datetime, timezone
from decimal import Decimal

import pytest

from src.core.exceptions.bad_request_exception import BadRequestException
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.payment_mode_enum import PaymentMode
from src.shared.enums.result_enum import Result
from src.shared.enums.work_item_kind_enum import WorkItemKind
from src.shared.helpers.payment.allocate_work_item_amounts_helper import allocate_work_item_amounts
from src.shared.helpers.payment.build_payment_statement_lines_helper import build_payment_statement_lines
from src.shared.helpers.payment.calculate_payment_statement_totals_helper import (
    ContractFigures,
    calculate_payment_statement_totals,
    convert_totals_to_clp,
)
from src.shared.helpers.payment.calculate_verified_progress_helper import calculate_verified_progress
from src.shared.helpers.payment.describe_contract_warnings_helper import describe_contract_warnings
from src.shared.helpers.payment.resolve_evidence_progress_helper import resolve_evidence_progress
from src.shared.helpers.rules.tests.rules_support import build_evidence, build_photo
from src.shared.schemas.work_item_schema import WorkItemSchema

CUTOFF = date(2027, 12, 15)
D = Decimal
# Edificio Mirador Los Aromos: costo directo total, GG 13 %, utilidades 7 %, retención 5 %, IVA 19 %, UF 41.000.
MIRADOR_DIRECT_COST = D("194886.80659009755")
MIRADOR_CONTRACT = ContractFigures(
    overhead_pct=D(13), profit_pct=D(7), retention_pct=D(5), vat_pct=D(19), currency="UF", uf_value=D(41000)
)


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


def mirador_items() -> list[WorkItemSchema]:
    return [
        build_item("I11", "1.1", 272, declared_pct=100),
        build_item("I12", "1.2", 362, declared_pct=100),
        build_item("I21", "2.1", 14, declared_pct=98),
        build_item("H1", "9.1", 0, kind=WorkItemKind.CONTROL),
    ]


def mirador_amounts() -> dict[str, Decimal]:
    return allocate_work_item_amounts(mirador_items(), MIRADOR_DIRECT_COST)


class TestAllocateWorkItemAmounts:
    def test_contracted_amount_is_the_total_direct_cost_times_the_weight(self):
        # 194.886,81 UF × 272 / 10.000 = 5.300,92 UF; × 362 / 10.000 = 7.054,90; × 14 / 10.000 = 272,84.
        assert mirador_amounts() == {"I11": D("5300.92"), "I12": D("7054.90"), "I21": D("272.84")}

    def test_skips_control_items_and_items_without_weight(self):
        items = [build_item("P1", "1", 5000), build_item("P0", "2", 0), build_item("H1", "3", 5000, kind=WorkItemKind.CONTROL)]

        assert allocate_work_item_amounts(items, D(1000)) == {"P1": D("500.00")}

    def test_amounts_add_up_to_the_direct_cost_when_weights_add_up_to_10000(self):
        items = [build_item("A", "1", 3333), build_item("B", "2", 3333), build_item("C", "3", 3334)]

        amounts = allocate_work_item_amounts(items, D("100.00"))

        assert amounts == {"A": D("33.33"), "B": D("33.33"), "C": D("33.34")}
        assert sum(amounts.values()) == D("100.00")


class TestCalculateVerifiedProgress:
    def test_milestone_pays_in_full_when_the_latest_approved_evidence_complies(self):
        evidences = [verified("E1", "I11", date(2027, 12, 1))]

        progress = calculate_verified_progress(evidences, CUTOFF, PaymentMode.MILESTONE)

        assert progress.pct == 100
        assert progress.evidence_ids == ["E1"]

    def test_milestone_pays_nothing_when_the_latest_approved_evidence_does_not_comply(self):
        evidences = [
            verified("E1", "I11", date(2027, 11, 1), captured_day=1),
            verified("E2", "I11", date(2027, 12, 1), result=Result.OBSERVED, captured_day=2),
        ]

        assert calculate_verified_progress(evidences, CUTOFF, PaymentMode.MILESTONE).pct == 0

    def test_milestone_ignores_the_percentage(self):
        evidences = [verified("E1", "I11", date(2027, 12, 1), progress_pct=40)]

        assert calculate_verified_progress(evidences, CUTOFF, PaymentMode.MILESTONE).pct == 100

    def test_only_counts_evidences_approved_by_the_cutoff(self):
        evidences = [
            verified("E1", "I11", date(2027, 12, 20)),
            verified("E2", "I11", date(2027, 12, 1), status=EvidenceStatus.PENDING),
            verified("E3", "I11", date(2027, 12, 1), status=EvidenceStatus.REJECTED),
        ]

        progress = calculate_verified_progress(evidences, CUTOFF, PaymentMode.MILESTONE)

        assert progress.pct == 0
        assert progress.evidence_ids == []

    def test_partial_pays_the_percentage_of_the_latest_approved_evidence(self):
        evidences = [
            verified("E1", "I12", date(2027, 11, 1), progress_pct=80, captured_day=1),
            verified("E2", "I12", date(2027, 12, 1), progress_pct=50, captured_day=2),
        ]

        progress = calculate_verified_progress(evidences, CUTOFF, PaymentMode.PARTIAL)

        assert progress.pct == 50
        assert progress.evidence_ids == ["E1", "E2"]

    def test_partial_without_a_percentage_counts_100_if_it_complies_and_0_if_not(self):
        complies = [verified("E1", "I11", date(2027, 12, 1))]
        fails = [verified("E2", "I21", date(2027, 12, 1), result=Result.OBSERVED)]

        assert calculate_verified_progress(complies, CUTOFF, PaymentMode.PARTIAL).pct == 100
        assert calculate_verified_progress(fails, CUTOFF, PaymentMode.PARTIAL).pct == 0


class TestBuildPaymentStatementLines:
    def test_mirador_by_milestone_pays_only_what_complies(self):
        evidences = [
            verified("E1", "I11", date(2027, 12, 1)),
            verified("E2", "I12", date(2027, 12, 1), result=Result.OBSERVED),
        ]

        lines = build_payment_statement_lines(
            mirador_items(), mirador_amounts(), evidences, CUTOFF, PaymentMode.MILESTONE, {}
        )

        assert [(line.edt_code, line.verified_pct, line.period_amount, line.pending_amount) for line in lines] == [
            ("1.1", 100, D("5300.92"), D("0.00")),
            ("1.2", 0, D("0.00"), D("7054.90")),
            ("2.1", 0, D("0.00"), D("267.38")),
        ]
        assert lines[0].evidence_ids == ["E1"]

    def test_mirador_partial_pays_the_verified_percentage(self):
        evidences = [
            verified("E1", "I11", date(2027, 12, 1)),
            verified("E2", "I12", date(2027, 12, 1), progress_pct=50),
        ]

        lines = build_payment_statement_lines(
            mirador_items(), mirador_amounts(), evidences, CUTOFF, PaymentMode.PARTIAL, {}
        )

        assert [(line.edt_code, line.verified_pct, line.accumulated_amount, line.pending_amount) for line in lines] == [
            ("1.1", 100, D("5300.92"), D("0.00")),
            ("1.2", 50, D("3527.45"), D("3527.45")),
            ("2.1", 0, D("0.00"), D("267.38")),
        ]

    def test_previous_is_what_approved_statements_paid_and_period_is_the_rest(self):
        evidences = [verified("E2", "I12", date(2027, 12, 1), progress_pct=80)]

        lines = build_payment_statement_lines(
            mirador_items(), mirador_amounts(), evidences, CUTOFF, PaymentMode.PARTIAL, {"I12": D("3527.45")}
        )

        line = next(line for line in lines if line.work_item_id == "I12")
        assert (line.accumulated_amount, line.previous_amount, line.period_amount) == (
            D("5643.92"),
            D("3527.45"),
            D("2116.47"),
        )

    def test_declared_percentage_edited_in_the_draft_wins_over_the_gantt(self):
        lines = build_payment_statement_lines(
            mirador_items(), mirador_amounts(), [], CUTOFF, PaymentMode.MILESTONE, {}, {"I21": D(50)}
        )

        line = next(line for line in lines if line.work_item_id == "I21")
        assert line.declared_pct == 50
        assert line.pending_amount == D("136.42")


class TestCalculatePaymentStatementTotals:
    def test_mirador_overhead_profit_retention_vat_and_total(self):
        lines = build_payment_statement_lines(
            mirador_items(),
            mirador_amounts(),
            [verified("E1", "I11", date(2027, 12, 1))],
            CUTOFF,
            PaymentMode.MILESTONE,
            {},
        )

        totals = calculate_payment_statement_totals(lines, MIRADOR_CONTRACT)

        # Neto = 5.300,92 + 13 % (689,12) + 7 % (371,06) = 6.361,10; retención 5 % = 318,06; IVA 19 % = 1.208,61.
        assert (totals.period_direct_cost, totals.overhead, totals.profit, totals.net) == (
            D("5300.92"),
            D("689.12"),
            D("371.06"),
            D("6361.10"),
        )
        assert (totals.retention, totals.vat, totals.total_to_pay) == (D("318.06"), D("1208.61"), D("7251.65"))
        assert totals.pending_direct_cost == D("7322.28")

    def test_converts_the_period_totals_to_whole_pesos_with_the_uf_value(self):
        lines = build_payment_statement_lines(
            mirador_items(),
            mirador_amounts(),
            [verified("E1", "I11", date(2027, 12, 1))],
            CUTOFF,
            PaymentMode.MILESTONE,
            {},
        )
        totals = calculate_payment_statement_totals(lines, MIRADOR_CONTRACT)

        clp = convert_totals_to_clp(totals, MIRADOR_CONTRACT)

        assert clp is not None
        assert (clp.period_direct_cost, clp.total_to_pay) == (217_337_720, 297_317_650)

    def test_shows_no_pesos_without_a_uf_value(self):
        contract = ContractFigures(currency="UF")
        totals = calculate_payment_statement_totals([], contract)

        assert convert_totals_to_clp(totals, contract) is None


class TestDescribeContractWarnings:
    def test_lists_the_missing_contract_figures(self):
        warnings = describe_contract_warnings(ContractFigures(overhead_pct=D(13), profit_pct=D(7), vat_pct=D(19), currency="UF"))

        assert warnings == [
            "El contrato no indica retención: se calcula en 0 %",
            "El contrato no indica el valor de la UF: los totales no se muestran en pesos",
        ]


class TestResolveEvidenceProgress:
    def test_drops_the_percentage_in_milestone_projects(self):
        assert resolve_evidence_progress(PaymentMode.MILESTONE.value, 40) is None

    def test_keeps_an_optional_percentage_from_0_to_100_in_partial_projects(self):
        assert resolve_evidence_progress(PaymentMode.PARTIAL.value, 0) == 0
        assert resolve_evidence_progress(PaymentMode.PARTIAL.value, 50) == 50
        assert resolve_evidence_progress(PaymentMode.PARTIAL.value, None) is None

    def test_rejects_a_percentage_out_of_range(self):
        with pytest.raises(BadRequestException):
            resolve_evidence_progress(PaymentMode.PARTIAL.value, 101)
