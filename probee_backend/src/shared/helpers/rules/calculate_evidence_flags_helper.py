from datetime import datetime, timedelta

from src.shared.constants.evidence_constants import STALE_PHOTO_HOURS
from src.shared.enums.flag_enum import Flag
from src.shared.helpers.rules.are_photos_duplicate_helper import are_photos_duplicate
from src.shared.helpers.rules.recalculate_location_flags_helper import location_flags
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
            # Fuera de zona, o sin geocerca si la obra aún no está ubicada (centro en 0, 0).
            flags |= location_flags([(photo.lat, photo.lon)], geofence)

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
