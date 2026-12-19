from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.bearer_scheme import bearer_scheme
from src.modules.auth.services.authenticate_tenant_user_service import (
    AuthenticateTenantUserService,
)
from src.modules.tenant_user.repositories.find_tenant_user_repository import (
    FindTenantUserRepository,
)
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


async def get_current_tenant_user(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    session: AsyncSession = Depends(get_session),
) -> TenantPrincipalSchema:
    authenticate_tenant_user_service = AuthenticateTenantUserService(
        FindTenantUserRepository(session)
    )
    principal = await authenticate_tenant_user_service.execute(
        credentials.credentials if credentials else None
    )
    request.state.tenant_principal = principal
    return principal
