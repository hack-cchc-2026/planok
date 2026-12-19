from collections import defaultdict

from src.shared.schemas.evidence_schema import EvidenceSchema


def group_evidences_by_work_item(
    evidences: list[EvidenceSchema],
) -> dict[str, list[EvidenceSchema]]:
    grouped_evidences: dict[str, list[EvidenceSchema]] = defaultdict(list)

    for evidence in evidences:
        grouped_evidences[evidence.work_item_id].append(evidence)

    return dict(grouped_evidences)
