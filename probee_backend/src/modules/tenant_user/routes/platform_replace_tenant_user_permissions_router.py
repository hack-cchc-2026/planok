from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.get_current_platform_admin_guard import get_current_platform_admin
from src.modules.tenant_user.repositories.find_tenant_user_repository import (
    FindTenantUserRepository,
)
from src.modules.tenant_user.repositories.replace_tenant_user_permissions_repository import (
    ReplaceTenantUserPermissionsRepository,
)
from src.modules.tenant_user.services.replace_tenant_user_permissions_service import (
    ReplaceTenantUserPermissionsService,
)
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema
from src.shared.schemas.tenant_user_schemas import (
    ReplacePermissionsRequestSchema,
    TenantUserSchema,
)

router = APIRouter(tags=["platform"])


@router.put(
    "/platform/tenants/{tenant_id}/users/{user_id}/permissions",
    response_model=TenantUserSchema,
    status_code=status.HTTP_200_OK,
)
async def platform_replace_tenant_user_permissions(
    tenant_id: str,
    user_id: str,
    request: ReplacePermissionsRequestSchema,
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
    session: AsyncSession = Depends(get_session),
) -> TenantUserSchema:
    replace_permissions_service = ReplaceTenantUserPermissionsService(
        FindTenantUserRepository(session),
        ReplaceTenantUserPermissionsRepository(session),
    )
    return await replace_permissions_service.execute(tenant_id, user_id, request.permissions)
