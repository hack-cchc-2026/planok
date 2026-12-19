from io import BytesIO

from PIL import Image

from src.shared.constants.evidence_constants import MAX_IMAGE_PIXELS
from src.shared.constants.photo_constants import IMAGE_FORMAT_CONTENT_TYPES


def detect_image_content_type(content: bytes) -> str | None:
    try:
        with Image.open(BytesIO(content)) as image:
            if image.width * image.height > MAX_IMAGE_PIXELS:
                return None

            image.verify()

            return IMAGE_FORMAT_CONTENT_TYPES.get(image.format or "")
    except Exception:
        return None
