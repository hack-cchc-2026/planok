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

# Las fotos de evidencia se guardan bajo este prefijo en el almacenamiento común (disco o S3).
PHOTO_STORAGE_PREFIX = "photos/"
