from unittest.mock import AsyncMock

import pytest
from botocore.exceptions import ClientError

from src.core.exceptions.not_found_exception import NotFoundException
from src.shared.services.storage.read_photo_service import ReadPhotoService
from src.shared.services.storage.save_photo_service import SavePhotoService


def build_client_error(code: str) -> ClientError:
    return ClientError({"Error": {"Code": code, "Message": "x"}}, "GetObject")


class TestSavePhotoService:
    @pytest.mark.unit
    async def test_saves_under_the_photos_prefix(self):
        storage_client = AsyncMock()

        await SavePhotoService(storage_client).execute("key.jpg", b"data", "image/jpeg")

        storage_client.save.assert_awaited_once_with("photos/key.jpg", b"data", "image/jpeg")


class TestReadPhotoService:
    @pytest.mark.unit
    async def test_returns_the_content_and_the_type_from_the_extension(self):
        storage_client = AsyncMock()
        storage_client.load.return_value = b"data"

        content, content_type = await ReadPhotoService(storage_client).execute("key.png")

        assert (content, content_type) == (b"data", "image/png")
        storage_client.load.assert_awaited_once_with("photos/key.png")

    @pytest.mark.unit
    @pytest.mark.parametrize("error", [FileNotFoundError(), build_client_error("NoSuchKey"), build_client_error("404")])
    async def test_a_missing_object_is_not_found(self, error: Exception):
        storage_client = AsyncMock()
        storage_client.load.side_effect = error

        with pytest.raises(NotFoundException):
            await ReadPhotoService(storage_client).execute("key.png")

    @pytest.mark.unit
    async def test_other_storage_errors_are_not_hidden(self):
        storage_client = AsyncMock()
        storage_client.load.side_effect = build_client_error("AccessDenied")

        with pytest.raises(ClientError):
            await ReadPhotoService(storage_client).execute("key.png")
