from datetime import datetime, timedelta

import jwt

from src.shared.constants.auth_constants import TOKEN_ALGORITHM, TOKEN_ISSUER


def create_access_token(
    subject: str,
    audience: str,
    secret: str,
    now: datetime,
    expires_in: timedelta,
    extra_claims: dict | None = None,
) -> str:
    claims = {
        **(extra_claims or {}),
        "iss": TOKEN_ISSUER,
        "sub": subject,
        "aud": audience,
        "iat": int(now.timestamp()),
        "exp": int((now + expires_in).timestamp()),
    }
    return jwt.encode(claims, secret, algorithm=TOKEN_ALGORITHM)
