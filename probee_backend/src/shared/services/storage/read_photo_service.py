from src.core.clients.storage_client import StorageClient
from src.core.exceptions.not_found_exception import NotFoundException
from src.shared.constants.photo_constants import CONTENT_TYPE_EXTENSIONS, PHOTO_STORAGE_PREFIX
from src.shared.helpers.storage.is_storage_object_missing_helper import (
    is_storage_object_missing,
)

EXTENSION_CONTENT_TYPES = {extension: content_type for content_type, extension in CONTENT_TYPE_EXTENSIONS.items()}


class ReadPhotoService:
    def __init__(self, storage_client: StorageClient):
        self.storage_client = storage_client

    async def execute(self, key: str) -> tuple[bytes, str]:
        try:
            content = await self.storage_client.load(f"{PHOTO_STORAGE_PREFIX}{key}")
        except Exception as error:
            if is_storage_object_missing(error):
                raise NotFoundException("No se encontró la foto") from error
            raise
        extension = key.rsplit(".", 1)[-1]
        return content, EXTENSION_CONTENT_TYPES.get(extension, "application/octet-stream")
