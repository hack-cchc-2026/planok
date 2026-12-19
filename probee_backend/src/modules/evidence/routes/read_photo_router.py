from fastapi import APIRouter, Request, Response, status

from src.core.exceptions.not_found_exception import NotFoundException
from src.shared.constants.photo_constants import PHOTO_CACHE_CONTROL
from src.shared.helpers.evidence.is_valid_photo_key_helper import is_valid_photo_key
from src.shared.services.storage.read_photo_service import ReadPhotoService

router = APIRouter(tags=["evidence"])


@router.get("/photos/{photo_key}", status_code=status.HTTP_200_OK)
async def read_photo(photo_key: str, request: Request) -> Response:
    if not is_valid_photo_key(photo_key):
        raise NotFoundException("No se encontró la foto")

    read_photo_service = ReadPhotoService(request.app.state.storage_client)
    content, content_type = await read_photo_service.execute(photo_key)

    return Response(
        content=content,
        media_type=content_type,
        headers={"Cache-Control": PHOTO_CACHE_CONTROL},
    )
