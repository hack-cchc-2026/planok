from botocore.exceptions import ClientError

MISSING_ERROR_CODES = {"404", "NoSuchKey", "NotFound"}


def is_storage_object_missing(error: ClientError) -> bool:
    return error.response.get("Error", {}).get("Code") in MISSING_ERROR_CODES
