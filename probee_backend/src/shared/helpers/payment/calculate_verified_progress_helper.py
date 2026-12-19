from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from src.shared.constants.payment_constants import FULL_PCT
from src.shared.enums.evidence_status_enum import EvidenceStatus
from src.shared.enums.payment_mode_enum import PaymentMode
from src.shared.enums.result_enum import Result
from src.shared.helpers.payment.money_helper import to_decimal
from src.shared.helpers.rules.find_current_evidence_helper import find_current_evidence
from src.shared.schemas.evidence_schema import EvidenceSchema


@dataclass(frozen=True)
class VerifiedProgress:
    pct: Decimal
    # Evidencias aprobadas hasta la fecha de corte que respaldan la partida.
    evidence_ids: list[str]


def _approved_by(evidence: EvidenceSchema, cutoff_date: date) -> bool:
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
    """Avance verificado de una partida a la fecha de corte. Solo cuentan evidencias aprobadas por el
    revisor hasta esa fecha; la que vale es la última (la vigente).

    - Por hito: 100 % si la última cumple (partida cumplida); si no, 0 %.
    - Parcial: el % de la última. Si no trae % y cumple, 100 %; si no trae % y no cumple, 0 %.
    """
    approved = [evidence for evidence in evidences if _approved_by(evidence, cutoff_date)]
    current = find_current_evidence(approved)
    evidence_ids = [evidence.id for evidence in approved]
    if current is None:
        return VerifiedProgress(Decimal(0), [])
    complies = current.result == Result.COMPLIES
    if payment_mode == PaymentMode.MILESTONE:
        return VerifiedProgress(FULL_PCT if complies else Decimal(0), evidence_ids)
    if current.progress_pct is not None:
        pct = min(max(to_decimal(current.progress_pct), Decimal(0)), FULL_PCT)
    else:
        pct = FULL_PCT if complies else Decimal(0)
    return VerifiedProgress(pct, evidence_ids)
