from datetime import datetime

from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.oauth.models.oauth_authorization_code_model import OAuthAuthorizationCode


class OAuthAuthorizationCodeRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, code: OAuthAuthorizationCode) -> None:
        self.session.add(code)
        await self.session.commit()

    async def consume(self, code_hash: str, now: datetime) -> OAuthAuthorizationCode | None:
        """Marca el código como usado de forma atómica. Devuelve None si no existe o ya se usó."""
        result = await self.session.execute(
            update(OAuthAuthorizationCode)
            .where(OAuthAuthorizationCode.code_hash == code_hash, OAuthAuthorizationCode.used_at.is_(None))
            .values(used_at=now)
            .returning(OAuthAuthorizationCode)
        )
        code = result.scalar_one_or_none()
        await self.session.commit()
        return code
