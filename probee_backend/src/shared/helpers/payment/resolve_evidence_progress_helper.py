from src.core.exceptions.bad_request_exception import BadRequestException
from src.shared.constants.payment_constants import MAX_PROGRESS_PCT, MIN_PROGRESS_PCT, PROGRESS_OUT_OF_RANGE_MESSAGE
from src.shared.enums.payment_mode_enum import PaymentMode


def resolve_evidence_progress(payment_mode: str | None, progress_pct: float | None) -> float | None:
    """El avance de la partida que anota quien registra o revisa una evidencia: opcional, de 0 a 100.
    Solo se guarda en proyectos que pagan por avance parcial; por hito se descarta."""
    if payment_mode != PaymentMode.PARTIAL.value or progress_pct is None:
        return None
    if not MIN_PROGRESS_PCT <= progress_pct <= MAX_PROGRESS_PCT:
        raise BadRequestException(PROGRESS_OUT_OF_RANGE_MESSAGE, "progressPct")
    return round(progress_pct, 2)
