from src.core.exceptions.bad_request_exception import BadRequestException
from src.shared.helpers.evidence.build_photo_storage_key_helper import (
    build_photo_storage_key,
)
from src.shared.helpers.evidence.compute_dhash_helper import compute_dhash
from src.shared.helpers.evidence.compute_sha256_helper import compute_sha256
from src.shared.helpers.evidence.detect_image_content_type_helper import (
    detect_image_content_type,
)
from src.shared.schemas.analyzed_photo_schema import AnalyzedPhotoSchema
from src.shared.schemas.photo_schema import PhotoSchema
from src.shared.schemas.uploaded_photo_schema import UploadedPhotoSchema


def analyze_photo_upload(
    uploaded_photo: UploadedPhotoSchema,
    max_bytes: int,
    url_prefix: str,
) -> AnalyzedPhotoSchema:
    content = uploaded_photo.content

    if not content:
        raise BadRequestException("Una de las fotos está vacía", "photos")

    if len(content) > max_bytes:
        raise BadRequestException("Una de las fotos supera el tamaño permitido", "photos")

    content_type = detect_image_content_type(content)

    if content_type is None:
        raise BadRequestException("Solo se aceptan imágenes JPEG, PNG o WebP", "photos")

    server_hash = compute_sha256(content)

    if server_hash != uploaded_photo.meta.hash.lower():
        raise BadRequestException("La foto se alteró al subirla", "photos")

    key = build_photo_storage_key(content_type)
    photo = PhotoSchema(
        url=f"{url_prefix}/{key}",
        hash=server_hash,
        perceptual_hash=compute_dhash(content),
        lat=uploaded_photo.meta.lat,
        lon=uploaded_photo.meta.lon,
        captured_at=uploaded_photo.meta.captured_at,
    )

    return AnalyzedPhotoSchema(
        photo=photo,
        key=key,
        content_type=content_type,
        content=content,
    )
