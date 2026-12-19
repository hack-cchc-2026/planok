from enum import StrEnum


class WorkItemStatus(StrEnum):
    COMPLETED = "cumplida"
    OBSERVED = "observada"
    IN_REVIEW = "en_revision"
    LATE = "atrasada"
    PENDING = "pendiente"
