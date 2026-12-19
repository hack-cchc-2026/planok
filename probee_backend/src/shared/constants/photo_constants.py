IMAGE_FORMAT_CONTENT_TYPES = {
    "JPEG": "image/jpeg",
    "PNG": "image/png",
    "WEBP": "image/webp",
}

CONTENT_TYPE_EXTENSIONS = {
    "image/jpeg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
}

PHOTO_KEY_PATTERN = r"^[0-9a-f]{32}\.(jpg|png|webp)$"
PHOTO_CACHE_CONTROL = "public, max-age=31536000, immutable"
