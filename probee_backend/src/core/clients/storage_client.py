import asyncio
from pathlib import Path
from typing import Protocol

from src.core.config import settings


class StorageClient(Protocol):
    async def save(self, key: str, data: bytes, content_type: str) -> None: ...

    async def load(self, key: str) -> bytes: ...


class LocalStorageClient:
    def __init__(self, base_dir: str):
        self.base_dir = Path(base_dir).resolve()

    def _path(self, key: str) -> Path:
        path = (self.base_dir / key).resolve()
        if self.base_dir not in path.parents:
            raise ValueError("invalid storage key")
        return path

    async def save(self, key: str, data: bytes, content_type: str) -> None:
        path = self._path(key)
        await asyncio.to_thread(path.parent.mkdir, parents=True, exist_ok=True)
        await asyncio.to_thread(path.write_bytes, data)

    async def load(self, key: str) -> bytes:
        return await asyncio.to_thread(self._path(key).read_bytes)


class S3StorageClient:
    def __init__(self, bucket: str, region: str, endpoint_url: str | None):
        from src.shared.helpers.storage.build_storage_client_helper import build_storage_client

        self.bucket = bucket
        self.client = build_storage_client()

    async def save(self, key: str, data: bytes, content_type: str) -> None:
        await asyncio.to_thread(
            self.client.put_object,
            Bucket=self.bucket,
            Key=key,
            Body=data,
            ContentType=content_type,
            ServerSideEncryption="AES256",
        )

    async def load(self, key: str) -> bytes:
        response = await asyncio.to_thread(self.client.get_object, Bucket=self.bucket, Key=key)
        return await asyncio.to_thread(response["Body"].read)


_storage_client: StorageClient | None = None


def get_storage_client() -> StorageClient:
    global _storage_client
    if _storage_client is None:
        if settings.storage_backend == "s3":
            _storage_client = S3StorageClient(
                settings.storage_bucket, settings.storage_region, settings.storage_endpoint_url
            )
        else:
            _storage_client = LocalStorageClient(settings.storage_local_dir)
    return _storage_client
