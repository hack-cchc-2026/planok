from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.helpers.rules.get_evidence_captured_at_helper import (
    get_evidence_captured_at,
)
from src.shared.schemas.evidence_schema import EvidenceSchema


def find_current_evidence(evidences: list[EvidenceSchema]) -> EvidenceSchema | None:
    verified_evidences = [
        evidence
        for evidence in evidences
        if evidence.status == EvidenceStatus.VERIFIED
    ]

    if not verified_evidences:
        return None

    return max(verified_evidences, key=get_evidence_captured_at)
