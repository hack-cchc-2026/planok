import asyncio

from botocore.client import BaseClient
from botocore.exceptions import ClientError

from src.core.config import settings
from src.core.exceptions.not_found_exception import NotFoundException
from src.shared.helpers.storage.is_storage_object_missing_helper import (
    is_storage_object_missing,
)


class ReadPhotoService:
    def __init__(self, storage_client: BaseClient):
        self.storage_client = storage_client

    async def execute(self, key: str) -> tuple[bytes, str]:
        try:
            response = await asyncio.to_thread(
                self.storage_client.get_object,
                Bucket=settings.storage_bucket,
                Key=key,
            )
        except ClientError as error:
            if is_storage_object_missing(error):
                raise NotFoundException("No se encontró la foto") from error

            raise

        body = response["Body"]

        try:
            content = await asyncio.to_thread(body.read)
        finally:
            body.close()

        return content, response.get("ContentType", "application/octet-stream")
