from src.shared.helpers.rules.find_current_evidence_helper import find_current_evidence
from src.shared.helpers.rules.group_evidences_by_work_item_helper import (
    group_evidences_by_work_item,
)
from src.shared.schemas.evidence_schema import EvidenceSchema


def map_current_evidences(evidences: list[EvidenceSchema]) -> dict[str, EvidenceSchema]:
    current_evidences: dict[str, EvidenceSchema] = {}
    grouped_evidences = group_evidences_by_work_item(evidences)

    for work_item_id, work_item_evidences in grouped_evidences.items():
        current_evidence = find_current_evidence(work_item_evidences)

        if current_evidence is not None:
            current_evidences[work_item_id] = current_evidence

    return current_evidences
