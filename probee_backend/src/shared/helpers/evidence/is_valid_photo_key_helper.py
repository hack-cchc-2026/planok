import re

from src.shared.constants.photo_constants import PHOTO_KEY_PATTERN


def is_valid_photo_key(key: str) -> bool:
    return re.fullmatch(PHOTO_KEY_PATTERN, key) is not None
