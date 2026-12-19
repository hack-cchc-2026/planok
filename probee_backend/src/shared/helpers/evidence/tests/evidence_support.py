from datetime import datetime, timezone
from io import BytesIO
from random import Random

from PIL import Image

from src.shared.helpers.evidence.compute_sha256_helper import compute_sha256
from src.shared.schemas.photo_meta_schema import PhotoMetaSchema
from src.shared.schemas.uploaded_photo_schema import UploadedPhotoSchema

CENTER_LAT = -33.407028
CENTER_LON = -70.560556


def build_noise_image_bytes(seed: int, image_format: str = "JPEG", size: int = 96) -> bytes:
    generator = Random(seed)
    image = Image.new("RGB", (size, size))
    image.putdata([
        (generator.randrange(256), generator.randrange(256), generator.randrange(256))
        for _ in range(size * size)
    ])

    buffer = BytesIO()
    image.save(buffer, format=image_format)

    return buffer.getvalue()


def build_gradient_image_bytes(reverse: bool = False, size: int = 96, quality: int = 95) -> bytes:
    image = Image.new("L", (size, size))
    image.putdata([
        (size - 1 - column if reverse else column) * 255 // (size - 1)
        for _ in range(size)
        for column in range(size)
    ])

    buffer = BytesIO()
    image.convert("RGB").save(buffer, format="JPEG", quality=quality)

    return buffer.getvalue()


def build_uploaded_photo(
    content: bytes,
    lat: float | None = CENTER_LAT,
    lon: float | None = CENTER_LON,
    captured_at: datetime | None = None,
    declared_hash: str | None = None,
) -> UploadedPhotoSchema:
    return UploadedPhotoSchema(
        content=content,
        meta=PhotoMetaSchema(
            hash=declared_hash or compute_sha256(content),
            lat=lat,
            lon=lon,
            captured_at=captured_at or datetime.now(timezone.utc),
        ),
    )
