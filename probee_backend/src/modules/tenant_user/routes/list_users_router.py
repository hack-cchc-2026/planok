from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_permission_guard import require_permission
from src.modules.tenant_user.repositories.list_tenant_users_repository import (
    ListTenantUsersRepository,
)
from src.modules.tenant_user.services.list_tenant_users_service import (
    ListTenantUsersService,
)
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.shared.schemas.tenant_user_schemas import TenantUserSchema

router = APIRouter(tags=["users"])


@router.get(
    "/users",
    response_model=list[TenantUserSchema],
    status_code=status.HTTP_200_OK,
)
async def list_users(
    principal: TenantPrincipalSchema = Depends(require_permission(Module.USERS, PermissionAction.READ)),
    session: AsyncSession = Depends(get_session),
) -> list[TenantUserSchema]:
    return await ListTenantUsersService(ListTenantUsersRepository(session)).execute(
        principal.tenant_id
    )
