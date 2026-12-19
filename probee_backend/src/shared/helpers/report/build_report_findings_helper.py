from src.shared.constants.report_constants import FLAG_EXPLANATIONS
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.report_finding_kind_enum import ReportFindingKind
from src.shared.enums.result_enum import Result
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.report_finding_schema import ReportFindingSchema
from src.shared.schemas.work_item_schema import WorkItemSchema


def build_report_findings(
    evidences: list[EvidenceSchema],
    work_items: list[WorkItemSchema],
    current_evidences: dict[str, EvidenceSchema],
) -> list[ReportFindingSchema]:
    work_items_by_id = {work_item.id: work_item for work_item in work_items}
    findings = []
    for evidence in evidences:
        work_item = work_items_by_id.get(evidence.work_item_id)
        work_item_name = work_item.name if work_item is not None else evidence.work_item_id
        for flag in evidence.flags:
            findings.append(
                ReportFindingSchema(
                    kind=ReportFindingKind.FLAG,
                    evidence_id=evidence.id,
                    work_item_id=evidence.work_item_id,
                    work_item_name=work_item_name,
                    flag=flag,
                    explanation=FLAG_EXPLANATIONS[flag],
                )
            )
        current_evidence = current_evidences.get(evidence.work_item_id)
        is_current = current_evidence is not None and current_evidence.id == evidence.id
        is_pending = evidence.status == EvidenceStatus.PENDING

        if evidence.result == Result.OBSERVED and (is_pending or is_current):
            criteria_count = len(work_item.criteria) if work_item is not None else 0
            findings.append(
                ReportFindingSchema(
                    kind=ReportFindingKind.OBSERVED,
                    evidence_id=evidence.id,
                    work_item_id=evidence.work_item_id,
                    work_item_name=work_item_name,
                    explanation=(
                        f"Cumple {len(evidence.criteria_met)} de {criteria_count} criterios."
                    ),
                )
            )
    return findings
