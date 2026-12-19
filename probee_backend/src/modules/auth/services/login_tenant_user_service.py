import asyncio
from datetime import datetime, timedelta

from src.core.config import settings
from src.core.exceptions.unauthorized_exception import UnauthorizedException
from src.modules.tenant.repositories.find_tenant_by_slug_repository import (
    FindTenantBySlugRepository,
)
from src.modules.tenant_user.repositories.find_tenant_user_by_email_repository import (
    FindTenantUserByEmailRepository,
)
from src.shared.constants.auth_constants import (
    INVALID_CREDENTIALS_MESSAGE,
    TENANT_TOKEN_AUDIENCE,
)
from src.shared.helpers.auth.create_access_token_helper import create_access_token
from src.shared.helpers.auth.verify_password_helper import verify_password
from src.shared.helpers.tenant_user.build_tenant_principal_helper import (
    build_tenant_principal,
)
from src.shared.helpers.tenant_user.build_tenant_user_profile_helper import (
    build_tenant_user_profile,
)
from src.shared.schemas.auth_schemas import LoginRequestSchema, TenantLoginResponseSchema


class LoginTenantUserService:
    def __init__(
        self,
        find_tenant_by_slug_repository: FindTenantBySlugRepository,
        find_tenant_user_by_email_repository: FindTenantUserByEmailRepository,
    ):
        self.find_tenant_by_slug_repository = find_tenant_by_slug_repository
        self.find_tenant_user_by_email_repository = find_tenant_user_by_email_repository

    async def execute(self, request: LoginRequestSchema, now: datetime) -> TenantLoginResponseSchema:
        tenant = await self.find_tenant_by_slug_repository.execute(request.tenant_slug)
        user = None
        if tenant is not None and tenant.is_active:
            user = await self.find_tenant_user_by_email_repository.execute(tenant.id, request.email)

        is_valid = await asyncio.to_thread(
            verify_password,
            request.password,
            user.password_hash if user else None,
        )
        if user is None or not is_valid or not user.is_active:
            raise UnauthorizedException(INVALID_CREDENTIALS_MESSAGE)

        expires_in = timedelta(minutes=settings.jwt_expires_minutes)
        token = create_access_token(
            subject=user.id,
            audience=TENANT_TOKEN_AUDIENCE,
            secret=settings.jwt_secret,
            now=now,
            expires_in=expires_in,
            extra_claims={"tid": user.tenant_id},
        )
        principal = build_tenant_principal(user)
        return TenantLoginResponseSchema(
            access_token=token,
            expires_in=int(expires_in.total_seconds()),
            user=build_tenant_user_profile(principal),
        )
