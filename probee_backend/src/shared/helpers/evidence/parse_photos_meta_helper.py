import json
from datetime import timezone

from pydantic import ValidationError

from src.core.exceptions.bad_request_exception import BadRequestException
from src.shared.schemas.photo_meta_schema import PhotoMetaSchema

INVALID_META_MESSAGE = "Los datos de las fotos no son válidos"


def parse_photos_meta(raw_value: str) -> list[PhotoMetaSchema]:
    try:
        items = json.loads(raw_value)
    except json.JSONDecodeError as error:
        raise BadRequestException(INVALID_META_MESSAGE, "photosMeta") from error

    if not isinstance(items, list):
        raise BadRequestException(INVALID_META_MESSAGE, "photosMeta")

    try:
        photos_meta = [PhotoMetaSchema.model_validate(item) for item in items]
    except ValidationError as error:
        raise BadRequestException(INVALID_META_MESSAGE, "photosMeta") from error

    return [
        meta.model_copy(update={"captured_at": meta.captured_at.replace(tzinfo=timezone.utc)})
        if meta.captured_at.tzinfo is None
        else meta
        for meta in photos_meta
    ]
