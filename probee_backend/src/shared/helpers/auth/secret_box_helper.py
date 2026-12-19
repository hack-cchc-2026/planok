import base64
import hashlib

from cryptography.fernet import Fernet, InvalidToken

# Clave derivada de JWT_SECRET: si se cambia JWT_SECRET, hay que volver a cargar las claves de los modelos.
_CONTEXT = b"probee:llm-api-keys:v1"


def _fernet(secret: str) -> Fernet:
    key = hashlib.sha256(_CONTEXT + secret.encode()).digest()
    return Fernet(base64.urlsafe_b64encode(key))


def encrypt_secret(secret: str, value: str) -> str:
    return _fernet(secret).encrypt(value.encode()).decode()


def decrypt_secret(secret: str, token: str) -> str | None:
    try:
        return _fernet(secret).decrypt(token.encode()).decode()
    except (InvalidToken, ValueError):
        return None
