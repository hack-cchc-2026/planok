from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.helpers.rules.get_evidence_captured_at_helper import (
    get_evidence_captured_at,
)
from src.shared.schemas.backing_evidence_schema import BackingEvidenceSchema
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.work_item_schema import WorkItemSchema


def list_backing_evidences(
    work_items: list[WorkItemSchema],
    statuses: dict[str, WorkItemStatus],
    current_evidences: dict[str, EvidenceSchema],
) -> list[BackingEvidenceSchema]:
    backing_evidences = []
    for work_item in work_items:
        evidence = current_evidences.get(work_item.id)
        if statuses[work_item.id] != WorkItemStatus.COMPLETED or evidence is None:
            continue
        backing_evidences.append(
            BackingEvidenceSchema(
                evidence_id=evidence.id,
                work_item_id=work_item.id,
                work_item_name=work_item.name,
                zone_id=work_item.zone_id,
                photo_url=evidence.photos[0].url,
                reviewed_by=evidence.reviewed_by,
                reviewed_by_company=getattr(evidence, "reviewed_by_company", None),
                verified_at=evidence.reviewed_at or get_evidence_captured_at(evidence),
            )
        )
    return sorted(
        backing_evidences,
        key=lambda backing: (backing.verified_at, backing.work_item_id),
        reverse=True,
    )
