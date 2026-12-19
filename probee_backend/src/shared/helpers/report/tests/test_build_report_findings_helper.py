import pytest

from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.flag_enum import Flag
from src.shared.enums.report_finding_kind_enum import ReportFindingKind
from src.shared.enums.result_enum import Result
from src.shared.helpers.report.build_report_findings_helper import build_report_findings
from src.shared.helpers.rules.tests.rules_support import build_evidence, build_work_item


class TestBuildReportFindings:
    @pytest.mark.unit
    def test_builds_one_finding_per_flag_with_its_explanation(self):
        evidence = build_evidence("E1", "P01").model_copy(
            update={"flags": [Flag.REPEATED_PHOTO, Flag.NO_LOCATION]}
        )

        findings = build_report_findings([evidence], [build_work_item("P01")], {})

        result = [(finding.kind, finding.flag, finding.explanation) for finding in findings]
        assert result == [
            (ReportFindingKind.FLAG, Flag.REPEATED_PHOTO, "La misma foto ya se usó en otra evidencia."),
            (ReportFindingKind.FLAG, Flag.NO_LOCATION, "La foto no trae ubicación."),
        ]

    @pytest.mark.unit
    def test_reports_a_pending_observed_evidence_with_its_criteria_count(self):
        evidence = build_evidence("E1", "P01", EvidenceStatus.PENDING, Result.OBSERVED).model_copy(
            update={"criteria_met": ["One"]}
        )

        findings = build_report_findings([evidence], [build_work_item("P01")], {})

        result = [(finding.kind, finding.flag, finding.explanation) for finding in findings]
        assert result == [(ReportFindingKind.OBSERVED, None, "Cumple 1 de 2 criterios.")]

    @pytest.mark.unit
    def test_reports_the_current_verified_observed_evidence(self):
        evidence = build_evidence("E1", "P01", EvidenceStatus.VERIFIED, Result.OBSERVED)

        findings = build_report_findings([evidence], [build_work_item("P01")], {"P01": evidence})

        assert [(finding.kind, finding.evidence_id) for finding in findings] == [
            (ReportFindingKind.OBSERVED, "E1")
        ]

    @pytest.mark.unit
    def test_ignores_observed_evidences_that_are_neither_pending_nor_current(self):
        evidence = build_evidence("E1", "P01", EvidenceStatus.VERIFIED, Result.OBSERVED)

        findings = build_report_findings([evidence], [build_work_item("P01")], {})

        assert findings == []

    @pytest.mark.unit
    def test_falls_back_to_the_work_item_id_when_the_work_item_is_unknown(self):
        evidence = build_evidence("E1", "P99").model_copy(update={"flags": [Flag.OUT_OF_ZONE]})

        findings = build_report_findings([evidence], [], {})

        assert findings[0].work_item_name == "P99"
