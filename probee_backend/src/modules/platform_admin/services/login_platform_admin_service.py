import asyncio
from datetime import datetime, timedelta

from src.core.config import settings
from src.core.exceptions.unauthorized_exception import UnauthorizedException
from src.modules.platform_admin.repositories.find_platform_admin_by_email_repository import (
    FindPlatformAdminByEmailRepository,
)
from src.shared.constants.auth_constants import (
    INVALID_PLATFORM_CREDENTIALS_MESSAGE,
    PLATFORM_TOKEN_AUDIENCE,
)
from src.shared.helpers.auth.create_access_token_helper import create_access_token
from src.shared.helpers.auth.verify_password_helper import verify_password
from src.shared.schemas.auth_schemas import (
    PlatformAdminProfileSchema,
    PlatformLoginRequestSchema,
    PlatformLoginResponseSchema,
)


class LoginPlatformAdminService:
    def __init__(self, find_platform_admin_by_email_repository: FindPlatformAdminByEmailRepository):
        self.find_platform_admin_by_email_repository = find_platform_admin_by_email_repository

    async def execute(
        self,
        request: PlatformLoginRequestSchema,
        now: datetime,
    ) -> PlatformLoginResponseSchema:
        admin = await self.find_platform_admin_by_email_repository.execute(request.email)
        is_valid = await asyncio.to_thread(
            verify_password,
            request.password,
            admin.password_hash if admin else None,
        )
        if admin is None or not is_valid or not admin.is_active:
            raise UnauthorizedException(INVALID_PLATFORM_CREDENTIALS_MESSAGE)

        expires_in = timedelta(minutes=settings.jwt_expires_minutes)
        token = create_access_token(
            subject=admin.id,
            audience=PLATFORM_TOKEN_AUDIENCE,
            secret=settings.jwt_secret,
            now=now,
            expires_in=expires_in,
        )
        return PlatformLoginResponseSchema(
            access_token=token,
            expires_in=int(expires_in.total_seconds()),
            admin=PlatformAdminProfileSchema(id=admin.id, name=admin.name, email=admin.email),
        )
