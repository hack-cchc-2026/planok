from datetime import datetime

from src.shared.schemas.evidence_schema import EvidenceSchema


def get_evidence_captured_at(evidence: EvidenceSchema) -> datetime:
    return max(photo.captured_at for photo in evidence.photos)
