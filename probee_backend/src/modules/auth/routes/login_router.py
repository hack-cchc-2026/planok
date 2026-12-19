from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.exceptions.unauthorized_exception import UnauthorizedException
from src.modules.activity.services.record_activity_service import record_activity
from src.modules.auth.services.login_tenant_user_service import LoginTenantUserService
from src.modules.tenant.repositories.find_tenant_by_slug_repository import (
    FindTenantBySlugRepository,
)
from src.modules.tenant_user.repositories.find_tenant_user_by_email_repository import (
    FindTenantUserByEmailRepository,
)
from src.shared.enums.activity_channel_enum import ActivityChannel
from src.shared.enums.activity_status_enum import ActivityStatus
from src.shared.schemas.activity_schemas import ActivityEntrySchema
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
    try:
        response = await login_tenant_user_service.execute(request, datetime.now(timezone.utc))
    except UnauthorizedException:
        tenant = await FindTenantBySlugRepository(session).execute(request.tenant_slug)
        if tenant is not None:
            user = await FindTenantUserByEmailRepository(session).execute(tenant.id, request.email)
            await record_activity(
                ActivityEntrySchema(
                    tenant_id=tenant.id,
                    user_id=user.id if user else None,
                    user_name=user.name if user else "Desconocido",
                    user_email=request.email,
                    channel=ActivityChannel.WEB,
                    action="auth.login",
                    summary="Intento de ingreso fallido",
                    status=ActivityStatus.DENIED,
                )
            )
        raise

    await record_activity(
        ActivityEntrySchema(
            tenant_id=response.user.tenant.id,
            user_id=response.user.id,
            user_name=response.user.name,
            user_email=response.user.email,
            channel=ActivityChannel.WEB,
            action="auth.login",
            summary="Ingresó a Probee",
        )
    )
    return response
