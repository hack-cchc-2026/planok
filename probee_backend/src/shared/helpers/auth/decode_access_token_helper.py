import jwt

from src.shared.constants.auth_constants import TOKEN_ALGORITHM, TOKEN_ISSUER


def decode_access_token(token: str, audience: str, secret: str) -> dict | None:
    """Devuelve los claims si el token es válido para la audiencia indicada; si no, None."""
    try:
        return jwt.decode(
            token,
            secret,
            algorithms=[TOKEN_ALGORITHM],
            audience=audience,
            issuer=TOKEN_ISSUER,
            options={"require": ["exp", "iat", "sub", "aud", "iss"]},
        )
    except jwt.PyJWTError:
        return None
