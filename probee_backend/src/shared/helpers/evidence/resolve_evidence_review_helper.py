from datetime import date, datetime

from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.conflict_exception import ConflictException
from src.shared.constants.evidence_constants import MAX_REJECTION_REASON_LENGTH
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.helpers.evidence.build_reviewed_at_helper import build_reviewed_at
from src.shared.schemas.evidence_review_schema import EvidenceReviewSchema
from src.shared.schemas.review_evidence_schema import ReviewEvidenceSchema


def resolve_evidence_review(
    current_status: EvidenceStatus,
    review: ReviewEvidenceSchema,
    reviewer: str,
    simulated_today: date,
    now: datetime,
) -> EvidenceReviewSchema:
    if review.status == current_status:
        raise ConflictException(f"La evidencia ya está en estado «{current_status.value}»")

    if review.status == EvidenceStatus.PENDING:
        return EvidenceReviewSchema(status=EvidenceStatus.PENDING)

    if review.status == EvidenceStatus.VERIFIED:
        return EvidenceReviewSchema(
            status=EvidenceStatus.VERIFIED,
            reviewed_by=reviewer,
            reviewed_at=build_reviewed_at(simulated_today, now),
        )

    rejection_reason = (review.rejection_reason or "").strip()
    if not rejection_reason:
        raise BadRequestException("Escribe el motivo del rechazo", "rejectionReason")
    if len(rejection_reason) > MAX_REJECTION_REASON_LENGTH:
        raise BadRequestException(
            f"El motivo no puede superar los {MAX_REJECTION_REASON_LENGTH} caracteres",
            "rejectionReason",
        )

    return EvidenceReviewSchema(
        status=EvidenceStatus.REJECTED,
        reviewed_by=reviewer,
        reviewed_at=build_reviewed_at(simulated_today, now),
        rejection_reason=rejection_reason,
    )
