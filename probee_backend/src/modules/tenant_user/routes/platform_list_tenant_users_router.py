from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.get_current_platform_admin_guard import get_current_platform_admin
from src.modules.tenant_user.repositories.list_tenant_users_repository import (
    ListTenantUsersRepository,
)
from src.modules.tenant_user.services.list_tenant_users_service import (
    ListTenantUsersService,
)
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema
from src.shared.schemas.tenant_user_schemas import TenantUserSchema

router = APIRouter(tags=["platform"])


@router.get(
    "/platform/tenants/{tenant_id}/users",
    response_model=list[TenantUserSchema],
    status_code=status.HTTP_200_OK,
)
async def platform_list_tenant_users(
    tenant_id: str,
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
    session: AsyncSession = Depends(get_session),
) -> list[TenantUserSchema]:
    return await ListTenantUsersService(ListTenantUsersRepository(session)).execute(tenant_id)
