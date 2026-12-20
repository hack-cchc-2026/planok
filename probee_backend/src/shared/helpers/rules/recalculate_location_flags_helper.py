from src.shared.enums.flag_enum import Flag
from src.shared.helpers.project.locate_project_helper import is_geofence_set
from src.shared.helpers.rules.calculate_haversine_distance_helper import calculate_haversine_distance
from src.shared.schemas.geofence_schema import GeofenceSchema

LOCATION_FLAGS = (Flag.OUT_OF_ZONE, Flag.NO_GEOFENCE)


def location_flags(points: list[tuple[float | None, float | None]], geofence: GeofenceSchema) -> set[Flag]:
    """Banderas que dependen de la geocerca: fuera de zona, o sin geocerca si la obra no está ubicada."""
    flags: set[Flag] = set()
    for lat, lon in points:
        if lat is None or lon is None:
            continue
        if not is_geofence_set(geofence.lat, geofence.lon):
            flags.add(Flag.NO_GEOFENCE)
        elif calculate_haversine_distance(geofence.lat, geofence.lon, lat, lon) > geofence.radius_m:
            flags.add(Flag.OUT_OF_ZONE)
    return flags


def recalculate_location_flags(current: list[str], points: list[tuple[float | None, float | None]], geofence: GeofenceSchema) -> list[str]:
    """Vuelve a calcular solo las banderas de ubicación; las demás (foto repetida, antigua, sin ubicación) quedan."""
    kept = {Flag(value) for value in current if value in Flag._value2member_map_} - set(LOCATION_FLAGS)
    flags = kept | location_flags(points, geofence)
    return [flag.value for flag in Flag if flag in flags]
