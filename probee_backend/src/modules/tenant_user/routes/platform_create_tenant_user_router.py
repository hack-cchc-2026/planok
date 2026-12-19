from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.get_current_platform_admin_guard import get_current_platform_admin
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.modules.tenant_user.repositories.find_tenant_user_by_email_repository import (
    FindTenantUserByEmailRepository,
)
from src.modules.tenant_user.repositories.save_tenant_user_repository import (
    SaveTenantUserRepository,
)
from src.modules.tenant_user.services.create_tenant_user_service import (
    CreateTenantUserService,
)
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema
from src.shared.schemas.tenant_user_schemas import (
    CreateTenantUserRequestSchema,
    TenantUserSchema,
)

router = APIRouter(tags=["platform"])


@router.post(
    "/platform/tenants/{tenant_id}/users",
    response_model=TenantUserSchema,
    status_code=status.HTTP_201_CREATED,
)
async def platform_create_tenant_user(
    tenant_id: str,
    request: CreateTenantUserRequestSchema,
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
    session: AsyncSession = Depends(get_session),
) -> TenantUserSchema:
    create_tenant_user_service = CreateTenantUserService(
        FindTenantRepository(session),
        FindTenantUserByEmailRepository(session),
        SaveTenantUserRepository(session),
    )
    return await create_tenant_user_service.execute(
        tenant_id, request, datetime.now(timezone.utc)
    )
