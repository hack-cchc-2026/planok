import hashlib
import hmac


def _signature(secret: str, tenant_id: str, file_id: str, expires_at: int) -> str:
    message = f"{tenant_id}:{file_id}:{expires_at}".encode()
    return hmac.new(secret.encode(), message, hashlib.sha256).hexdigest()


def sign_file_url(api_base_path: str, secret: str, tenant_id: str, file_id: str, expires_at: int) -> str:
    """URL de descarga firmada y temporal (las etiquetas <img> no pueden enviar el token)."""
    signature = _signature(secret, tenant_id, file_id, expires_at)
    return f"{api_base_path}/files/{tenant_id}/{file_id}?exp={expires_at}&sig={signature}"


def verify_file_signature(
    secret: str,
    tenant_id: str,
    file_id: str,
    expires_at: int,
    signature: str,
    now_timestamp: int,
) -> bool:
    if expires_at < now_timestamp:
        return False
    expected = _signature(secret, tenant_id, file_id, expires_at)
    return hmac.compare_digest(expected, signature)
