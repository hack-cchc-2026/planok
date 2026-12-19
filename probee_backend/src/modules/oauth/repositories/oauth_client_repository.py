from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.oauth.models.oauth_client_model import OAuthClient


class OAuthClientRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def find(self, client_id: str) -> OAuthClient | None:
        return await self.session.get(OAuthClient, client_id)

    async def save(self, client: OAuthClient) -> OAuthClient:
        self.session.add(client)
        await self.session.commit()
        return client
