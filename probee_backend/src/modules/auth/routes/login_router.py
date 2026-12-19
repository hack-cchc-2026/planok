from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.modules.auth.services.login_tenant_user_service import LoginTenantUserService
from src.modules.tenant.repositories.find_tenant_by_slug_repository import (
    FindTenantBySlugRepository,
)
from src.modules.tenant_user.repositories.find_tenant_user_by_email_repository import (
    FindTenantUserByEmailRepository,
)
from src.shared.schemas.auth_schemas import LoginRequestSchema, TenantLoginResponseSchema

router = APIRouter(tags=["auth"])


@router.post(
    "/auth/login",
    response_model=TenantLoginResponseSchema,
    status_code=status.HTTP_200_OK,
)
async def login(
    request: LoginRequestSchema,
    session: AsyncSession = Depends(get_session),
) -> TenantLoginResponseSchema:
    login_tenant_user_service = LoginTenantUserService(
        FindTenantBySlugRepository(session),
        FindTenantUserByEmailRepository(session),
    )
    return await login_tenant_user_service.execute(request, datetime.now(timezone.utc))
