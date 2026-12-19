from datetime import datetime

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.oauth.models.oauth_client_model import OAuthClient
from src.modules.oauth.models.oauth_refresh_token_model import OAuthRefreshToken


class OAuthRefreshTokenRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, token: OAuthRefreshToken) -> None:
        self.session.add(token)
        await self.session.commit()

    async def find(self, token_hash: str) -> OAuthRefreshToken | None:
        return await self.session.get(OAuthRefreshToken, token_hash)

    async def mark_replaced(self, token_hash: str, now: datetime) -> bool:
        result = await self.session.execute(
            update(OAuthRefreshToken)
            .where(
                OAuthRefreshToken.token_hash == token_hash,
                OAuthRefreshToken.replaced_at.is_(None),
                OAuthRefreshToken.revoked_at.is_(None),
            )
            .values(replaced_at=now)
        )
        await self.session.commit()
        return result.rowcount == 1

    async def revoke_family(self, family_id: str, now: datetime) -> None:
        await self.session.execute(
            update(OAuthRefreshToken)
            .where(OAuthRefreshToken.family_id == family_id, OAuthRefreshToken.revoked_at.is_(None))
            .values(revoked_at=now)
        )
        await self.session.commit()

    async def revoke_user_client(self, tenant_id: str, user_id: str, client_id: str, now: datetime) -> int:
        result = await self.session.execute(
            update(OAuthRefreshToken)
            .where(
                OAuthRefreshToken.tenant_id == tenant_id,
                OAuthRefreshToken.user_id == user_id,
                OAuthRefreshToken.client_id == client_id,
                OAuthRefreshToken.revoked_at.is_(None),
            )
            .values(revoked_at=now)
        )
        await self.session.commit()
        return result.rowcount

    async def list_active_connections(self, tenant_id: str, user_id: str | None, now: datetime) -> list[dict]:
        query = (
            select(
                OAuthRefreshToken.user_id,
                OAuthRefreshToken.client_id,
                OAuthClient.client_name,
                func.min(OAuthRefreshToken.created_at).label("connected_at"),
                func.max(OAuthRefreshToken.created_at).label("last_used_at"),
                func.max(OAuthRefreshToken.scope).label("scope"),
            )
            .join(OAuthClient, OAuthClient.client_id == OAuthRefreshToken.client_id)
            .where(
                OAuthRefreshToken.tenant_id == tenant_id,
                OAuthRefreshToken.revoked_at.is_(None),
                OAuthRefreshToken.replaced_at.is_(None),
                OAuthRefreshToken.expires_at > now,
            )
            .group_by(OAuthRefreshToken.user_id, OAuthRefreshToken.client_id, OAuthClient.client_name)
        )
        if user_id is not None:
            query = query.where(OAuthRefreshToken.user_id == user_id)
        result = await self.session.execute(query)
        return [dict(row._mapping) for row in result.all()]
