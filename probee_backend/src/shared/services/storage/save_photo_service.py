import asyncio

from botocore.client import BaseClient

from src.core.config import settings


class SavePhotoService:
    def __init__(self, storage_client: BaseClient):
        self.storage_client = storage_client

    async def execute(self, key: str, content: bytes, content_type: str) -> None:
        await asyncio.to_thread(
            self.storage_client.put_object,
            Bucket=settings.storage_bucket,
            Key=key,
            Body=content,
            ContentType=content_type,
        )
