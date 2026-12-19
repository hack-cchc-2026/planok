from datetime import datetime, timedelta

from src.shared.constants.evidence_constants import STALE_PHOTO_HOURS
from src.shared.enums.flag_enum import Flag
from src.shared.helpers.rules.are_photos_duplicate_helper import are_photos_duplicate
from src.shared.helpers.rules.calculate_haversine_distance_helper import (
    calculate_haversine_distance,
)
from src.shared.schemas.geofence_schema import GeofenceSchema
from src.shared.schemas.photo_schema import PhotoSchema


def calculate_evidence_flags(
    photos: list[PhotoSchema],
    registered_at: datetime,
    geofence: GeofenceSchema,
    other_photos: list[PhotoSchema],
) -> list[Flag]:
    flags: set[Flag] = set()
    stale_limit = timedelta(hours=STALE_PHOTO_HOURS)

    for index, photo in enumerate(photos):
        if photo.lat is None or photo.lon is None:
            flags.add(Flag.NO_LOCATION)
        else:
            distance = calculate_haversine_distance(
                geofence.lat,
                geofence.lon,
                photo.lat,
                photo.lon,
            )

            if distance > geofence.radius_m:
                flags.add(Flag.OUT_OF_ZONE)

        if registered_at - photo.captured_at > stale_limit:
            flags.add(Flag.STALE_PHOTO)

        earlier_candidates = [*other_photos, *photos[:index]]
        is_repeated = any(
            candidate.captured_at <= photo.captured_at
            and are_photos_duplicate(photo, candidate)
            for candidate in earlier_candidates
        )

        if is_repeated:
            flags.add(Flag.REPEATED_PHOTO)

    return [flag for flag in Flag if flag in flags]
