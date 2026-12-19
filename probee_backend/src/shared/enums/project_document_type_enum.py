from enum import StrEnum


class ProjectDocumentType(StrEnum):
    BUDGET = "presupuesto"
    GANTT = "gantt"
    DATA_SHEET = "ficha"
    PLAN = "plano"
    SPECIALTY = "especialidad"
    OTHER = "otro"
