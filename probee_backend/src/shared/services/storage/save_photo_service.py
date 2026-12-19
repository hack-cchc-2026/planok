from src.core.clients.storage_client import StorageClient
from src.shared.constants.photo_constants import PHOTO_STORAGE_PREFIX


class SavePhotoService:
    def __init__(self, storage_client: StorageClient):
        self.storage_client = storage_client

    async def execute(self, key: str, content: bytes, content_type: str) -> None:
        await self.storage_client.save(f"{PHOTO_STORAGE_PREFIX}{key}", content, content_type)
