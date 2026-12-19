from uuid import uuid4

from src.shared.constants.photo_constants import CONTENT_TYPE_EXTENSIONS


def build_photo_storage_key(content_type: str) -> str:
    return f"{uuid4().hex}.{CONTENT_TYPE_EXTENSIONS[content_type]}"
