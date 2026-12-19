from src.shared.helpers.rules.calculate_evidence_flags_helper import (
    calculate_evidence_flags,
)
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.project_schema import ProjectSchema


def apply_seed_flags(
    evidences: list[EvidenceSchema],
    project: ProjectSchema,
) -> list[EvidenceSchema]:
    flagged_evidences = []

    for evidence in evidences:
        other_photos = [
            photo
            for other_evidence in evidences
            if other_evidence.id != evidence.id
            for photo in other_evidence.photos
        ]

        flags = calculate_evidence_flags(
            evidence.photos,
            evidence.registered_at,
            project.geofence,
            other_photos,
        )

        flagged_evidences.append(evidence.model_copy(update={"flags": flags}))

    return flagged_evidences
