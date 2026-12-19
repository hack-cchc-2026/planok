from enum import StrEnum


class EvidenceStatus(StrEnum):
    PENDING = "pendiente"
    VERIFIED = "verificada"
    REJECTED = "rechazada"
