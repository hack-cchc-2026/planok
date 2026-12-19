from src.shared.constants.evidence_constants import PERCEPTUAL_HASH_MAX_DISTANCE
from src.shared.helpers.rules.calculate_hamming_distance_helper import (
    calculate_hamming_distance,
)
from src.shared.schemas.photo_schema import PhotoSchema


def are_photos_duplicate(photo_a: PhotoSchema, photo_b: PhotoSchema) -> bool:
    if photo_a.hash == photo_b.hash:
        return True

    if photo_a.perceptual_hash is None or photo_b.perceptual_hash is None:
        return False

    distance = calculate_hamming_distance(
        photo_a.perceptual_hash,
        photo_b.perceptual_hash,
    )

    return distance <= PERCEPTUAL_HASH_MAX_DISTANCE
