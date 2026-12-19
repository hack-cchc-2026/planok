from math import asin, cos, radians, sin, sqrt

from src.shared.constants.evidence_constants import EARTH_RADIUS_M


def calculate_haversine_distance(
    latitude_a: float,
    longitude_a: float,
    latitude_b: float,
    longitude_b: float,
) -> float:
    delta_latitude = radians(latitude_b - latitude_a)
    delta_longitude = radians(longitude_b - longitude_a)

    haversine = (
        sin(delta_latitude / 2) ** 2
        + cos(radians(latitude_a))
        * cos(radians(latitude_b))
        * sin(delta_longitude / 2) ** 2
    )

    return 2 * EARTH_RADIUS_M * asin(sqrt(haversine))
