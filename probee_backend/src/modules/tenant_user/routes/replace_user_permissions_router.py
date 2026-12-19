from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_permission_guard import require_permission
from src.modules.tenant_user.repositories.find_tenant_user_repository import (
    FindTenantUserRepository,
)
from src.modules.tenant_user.repositories.replace_tenant_user_permissions_repository import (
    ReplaceTenantUserPermissionsRepository,
)
from src.modules.tenant_user.services.replace_tenant_user_permissions_service import (
    ReplaceTenantUserPermissionsService,
)
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.shared.schemas.tenant_user_schemas import (
    ReplacePermissionsRequestSchema,
    TenantUserSchema,
)

router = APIRouter(tags=["users"])


@router.put(
    "/users/{user_id}/permissions",
    response_model=TenantUserSchema,
    status_code=status.HTTP_200_OK,
)
async def replace_user_permissions(
    user_id: str,
    request: ReplacePermissionsRequestSchema,
    principal: TenantPrincipalSchema = Depends(require_permission(Module.USERS, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> TenantUserSchema:
    replace_permissions_service = ReplaceTenantUserPermissionsService(
        FindTenantUserRepository(session),
        ReplaceTenantUserPermissionsRepository(session),
    )
    return await replace_permissions_service.execute(
        principal.tenant_id, user_id, request.permissions, grantor=principal
    )
