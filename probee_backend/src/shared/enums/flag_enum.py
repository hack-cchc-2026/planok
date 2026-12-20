from enum import StrEnum


class Flag(StrEnum):
    REPEATED_PHOTO = "foto_repetida"
    OUT_OF_ZONE = "fuera_de_zona"
    STALE_PHOTO = "foto_antigua"
    NO_LOCATION = "sin_ubicacion"
    # La foto trae ubicación, pero la obra aún no está ubicada: no se puede saber si se tomó en la obra.
    NO_GEOFENCE = "sin_geocerca"
