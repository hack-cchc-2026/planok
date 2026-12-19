from enum import StrEnum


class Flag(StrEnum):
    REPEATED_PHOTO = "foto_repetida"
    OUT_OF_ZONE = "fuera_de_zona"
    STALE_PHOTO = "foto_antigua"
    NO_LOCATION = "sin_ubicacion"
