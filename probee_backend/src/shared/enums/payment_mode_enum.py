from enum import StrEnum


class PaymentMode(StrEnum):
    """Cómo se paga una partida: completa al verificarse (hito) o por el último porcentaje verificado."""

    MILESTONE = "hito"
    PARTIAL = "parcial"
