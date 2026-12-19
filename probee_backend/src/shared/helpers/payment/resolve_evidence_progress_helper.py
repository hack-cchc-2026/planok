from src.core.exceptions.bad_request_exception import BadRequestException
from src.shared.constants.payment_constants import MAX_PROGRESS_PCT, MIN_PROGRESS_PCT, PROGRESS_REQUIRED_MESSAGE
from src.shared.enums.payment_mode_enum import PaymentMode


def resolve_evidence_progress(payment_mode: str | None, progress_pct: float | None) -> float | None:
    """El porcentaje de avance de una evidencia: obligatorio si el proyecto se paga por avance
    parcial (1 a 100) y se descarta si se paga por hito."""
    if payment_mode != PaymentMode.PARTIAL.value:
        return None
    if progress_pct is None or not MIN_PROGRESS_PCT <= progress_pct <= MAX_PROGRESS_PCT:
        raise BadRequestException(PROGRESS_REQUIRED_MESSAGE, "progressPct")
    return round(progress_pct, 2)
