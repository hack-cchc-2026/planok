from enum import StrEnum


class WorkItemKind(StrEnum):
    # Suma al avance con su peso.
    PAYMENT = "pago"
    # Hito o actividad sin presupuesto: se sigue, pero pesa 0.
    CONTROL = "control"
