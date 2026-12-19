from botocore.exceptions import ClientError

MISSING_ERROR_CODES = {"404", "NoSuchKey", "NotFound"}


def is_storage_object_missing(error: Exception) -> bool:
    """True si el objeto no existe: en disco (FileNotFoundError) o en S3 (NoSuchKey)."""
    if isinstance(error, FileNotFoundError):
        return True
    if isinstance(error, ClientError):
        return error.response.get("Error", {}).get("Code") in MISSING_ERROR_CODES
    return False
