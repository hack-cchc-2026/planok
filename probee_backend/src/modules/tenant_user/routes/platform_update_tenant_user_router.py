from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.get_current_platform_admin_guard import get_current_platform_admin
from src.modules.tenant_user.repositories.find_tenant_user_repository import (
    FindTenantUserRepository,
)
from src.modules.tenant_user.repositories.save_tenant_user_repository import (
    SaveTenantUserRepository,
)
from src.modules.tenant_user.services.update_tenant_user_service import (
    UpdateTenantUserService,
)
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema
from src.shared.schemas.tenant_user_schemas import (
    TenantUserSchema,
    UpdateTenantUserRequestSchema,
)

router = APIRouter(tags=["platform"])


@router.patch(
    "/platform/tenants/{tenant_id}/users/{user_id}",
    response_model=TenantUserSchema,
    status_code=status.HTTP_200_OK,
)
async def platform_update_tenant_user(
    tenant_id: str,
    user_id: str,
    request: UpdateTenantUserRequestSchema,
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
    session: AsyncSession = Depends(get_session),
) -> TenantUserSchema:
    update_tenant_user_service = UpdateTenantUserService(
        FindTenantUserRepository(session),
        SaveTenantUserRepository(session),
    )
    return await update_tenant_user_service.execute(tenant_id, user_id, request)
