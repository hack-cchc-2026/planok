from enum import StrEnum


class CriteriaMethod(StrEnum):
    """Cómo se propuso un criterio: con reglas sobre el dibujo (sin modelo) o con el modelo de la organización."""

    RULES = "reglas"
    MODEL = "modelo"
