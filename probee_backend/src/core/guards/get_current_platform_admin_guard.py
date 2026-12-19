from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.bearer_scheme import bearer_scheme
from src.modules.platform_admin.repositories.find_platform_admin_repository import (
    FindPlatformAdminRepository,
)
from src.modules.platform_admin.services.authenticate_platform_admin_service import (
    AuthenticatePlatformAdminService,
)
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema


async def get_current_platform_admin(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: AsyncSession = Depends(get_session),
) -> PlatformPrincipalSchema:
    authenticate_platform_admin_service = AuthenticatePlatformAdminService(
        FindPlatformAdminRepository(session)
    )
    principal = await authenticate_platform_admin_service.execute(
        credentials.credentials if credentials else None
    )
    request.state.platform_principal = principal
    return principal
