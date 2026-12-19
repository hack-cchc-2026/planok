from src.core.exceptions.bad_request_exception import BadRequestException
from src.shared.schemas.geofence_schema import GeofenceSchema


def validate_geofence(geofence: GeofenceSchema) -> None:
    if not -90 <= geofence.lat <= 90:
        raise BadRequestException("La latitud debe estar entre -90 y 90", "geofence")
    if not -180 <= geofence.lon <= 180:
        raise BadRequestException("La longitud debe estar entre -180 y 180", "geofence")
    if geofence.radius_m <= 0:
        raise BadRequestException("El radio debe ser mayor a 0 metros", "geofence")
