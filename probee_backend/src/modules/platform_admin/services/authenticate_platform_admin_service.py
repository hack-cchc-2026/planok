from src.core.config import settings
from src.core.exceptions.unauthorized_exception import UnauthorizedException
from src.modules.platform_admin.repositories.find_platform_admin_repository import (
    FindPlatformAdminRepository,
)
from src.shared.constants.auth_constants import (
    PLATFORM_TOKEN_AUDIENCE,
    SESSION_EXPIRED_MESSAGE,
)
from src.shared.helpers.auth.decode_access_token_helper import decode_access_token
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema


class AuthenticatePlatformAdminService:
    def __init__(self, find_platform_admin_repository: FindPlatformAdminRepository):
        self.find_platform_admin_repository = find_platform_admin_repository

    async def execute(self, token: str | None) -> PlatformPrincipalSchema:
        if not token:
            raise UnauthorizedException("Ingresa para continuar")

        claims = decode_access_token(token, PLATFORM_TOKEN_AUDIENCE, settings.jwt_secret)
        if claims is None:
            raise UnauthorizedException(SESSION_EXPIRED_MESSAGE)

        admin = await self.find_platform_admin_repository.execute(claims["sub"])
        if admin is None or not admin.is_active:
            raise UnauthorizedException(SESSION_EXPIRED_MESSAGE)

        return PlatformPrincipalSchema(admin_id=admin.id, name=admin.name, email=admin.email)
