import boto3
from botocore.client import BaseClient
from botocore.config import Config

from src.core.config import settings


def build_storage_client() -> BaseClient:
    return boto3.client(
        "s3",
        endpoint_url=settings.storage_endpoint_url or None,
        region_name=settings.storage_region,
        aws_access_key_id=settings.storage_access_key or None,
        aws_secret_access_key=settings.storage_secret_key or None,
        config=Config(
            connect_timeout=settings.storage_timeout_seconds,
            read_timeout=settings.storage_timeout_seconds,
            retries={"max_attempts": settings.storage_max_retries},
        ),
    )
