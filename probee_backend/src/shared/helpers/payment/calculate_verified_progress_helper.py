from dataclasses import dataclass
from datetime import date

from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.payment_mode_enum import PaymentMode
from src.shared.enums.result_enum import Result
from src.shared.helpers.rules.find_current_evidence_helper import find_current_evidence
from src.shared.helpers.rules.get_evidence_captured_at_helper import get_evidence_captured_at
from src.shared.schemas.evidence_schema import EvidenceSchema

FULL_PCT = 100.0


@dataclass(frozen=True)
class VerifiedProgress:
    pct: float
    evidence_ids: list[str]


def _verified_by(evidence: EvidenceSchema, cutoff_date: date) -> bool:
    if evidence.status != EvidenceStatus.VERIFIED:
        return False
    # reviewedAt lleva la fecha de trabajo del proyecto: se compara con la fecha de corte.
    reviewed_on = (evidence.reviewed_at or evidence.registered_at).date()
    return reviewed_on <= cutoff_date


def calculate_verified_progress(
    evidences: list[EvidenceSchema],
    cutoff_date: date,
    payment_mode: PaymentMode,
) -> VerifiedProgress:
    """Avance verificado de una partida a la fecha de corte, con las evidencias que lo respaldan.

    Solo cuentan evidencias verificadas por el revisor hasta la fecha de corte.
    - Por hito: 100 % si la evidencia vigente (la última verificada) cumple; si no, 0 %.
    - Parcial: el porcentaje de la última evidencia verificada que cumple (sin porcentaje, 100 %).
    """
    verified = [evidence for evidence in evidences if _verified_by(evidence, cutoff_date)]

    if payment_mode == PaymentMode.MILESTONE:
        current = find_current_evidence(verified)
        if current is not None and current.result == Result.COMPLIES:
            return VerifiedProgress(FULL_PCT, [current.id])
        return VerifiedProgress(0.0, [])

    complying = [evidence for evidence in verified if evidence.result == Result.COMPLIES]
    if not complying:
        return VerifiedProgress(0.0, [])
    latest = max(complying, key=get_evidence_captured_at)
    pct = latest.progress_pct if latest.progress_pct is not None else FULL_PCT
    return VerifiedProgress(min(max(pct, 0.0), FULL_PCT), [latest.id])
