from src.shared.enums.flag_enum import Flag

FLAG_EXPLANATIONS = {
    Flag.REPEATED_PHOTO: "La misma foto ya se usó en otra evidencia.",
    Flag.OUT_OF_ZONE: "Se tomó lejos de la obra.",
    Flag.STALE_PHOTO: "Se tomó más de 24 horas antes de registrarla.",
    Flag.NO_LOCATION: "La foto no trae ubicación.",
    Flag.NO_GEOFENCE: "La obra aún no está ubicada: no se puede comprobar si la foto se tomó en ella.",
}
PERCENTAGE_SCALE = 100
