from unittest.mock import MagicMock

import pytest
from botocore.exceptions import ClientError

from src.core.config import settings
from src.core.exceptions.not_found_exception import NotFoundException
from src.shared.services.storage.read_photo_service import ReadPhotoService
from src.shared.services.storage.save_photo_service import SavePhotoService


def build_client_error(code: str) -> ClientError:
    return ClientError({"Error": {"Code": code, "Message": "x"}}, "GetObject")


class TestSavePhotoService:
    @pytest.mark.unit
    async def test_puts_the_object_in_the_configured_bucket(self):
        storage_client = MagicMock()

        await SavePhotoService(storage_client).execute("key.jpg", b"data", "image/jpeg")

        storage_client.put_object.assert_called_once_with(
            Bucket=settings.storage_bucket,
            Key="key.jpg",
            Body=b"data",
            ContentType="image/jpeg",
        )


class TestReadPhotoService:
    @pytest.mark.unit
    async def test_returns_the_content_and_closes_the_body(self):
        body = MagicMock()
        body.read.return_value = b"data"
        storage_client = MagicMock()
        storage_client.get_object.return_value = {"Body": body, "ContentType": "image/png"}

        content, content_type = await ReadPhotoService(storage_client).execute("key.png")

        assert (content, content_type) == (b"data", "image/png")
        body.close.assert_called_once()

    @pytest.mark.unit
    async def test_closes_the_body_even_when_reading_fails(self):
        body = MagicMock()
        body.read.side_effect = OSError("broken pipe")
        storage_client = MagicMock()
        storage_client.get_object.return_value = {"Body": body}

        with pytest.raises(OSError):
            await ReadPhotoService(storage_client).execute("key.png")

        body.close.assert_called_once()

    @pytest.mark.unit
    @pytest.mark.parametrize("code", ["NoSuchKey", "404", "NotFound"])
    async def test_a_missing_object_is_not_found(self, code: str):
        storage_client = MagicMock()
        storage_client.get_object.side_effect = build_client_error(code)

        with pytest.raises(NotFoundException):
            await ReadPhotoService(storage_client).execute("key.png")

    @pytest.mark.unit
    async def test_other_storage_errors_are_not_hidden(self):
        storage_client = MagicMock()
        storage_client.get_object.side_effect = build_client_error("AccessDenied")

        with pytest.raises(ClientError):
            await ReadPhotoService(storage_client).execute("key.png")
