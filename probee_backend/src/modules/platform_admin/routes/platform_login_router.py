from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.modules.platform_admin.repositories.find_platform_admin_by_email_repository import (
    FindPlatformAdminByEmailRepository,
)
from src.modules.platform_admin.services.login_platform_admin_service import (
    LoginPlatformAdminService,
)
from src.shared.schemas.auth_schemas import (
    PlatformLoginRequestSchema,
    PlatformLoginResponseSchema,
)

router = APIRouter(tags=["platform"])


@router.post(
    "/platform/auth/login",
    response_model=PlatformLoginResponseSchema,
    status_code=status.HTTP_200_OK,
)
async def platform_login(
    request: PlatformLoginRequestSchema,
    session: AsyncSession = Depends(get_session),
) -> PlatformLoginResponseSchema:
    login_platform_admin_service = LoginPlatformAdminService(
        FindPlatformAdminByEmailRepository(session)
    )
    return await login_platform_admin_service.execute(request, datetime.now(timezone.utc))
