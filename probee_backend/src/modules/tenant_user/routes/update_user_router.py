from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_permission_guard import require_permission
from src.modules.tenant_user.repositories.find_tenant_user_repository import (
    FindTenantUserRepository,
)
from src.modules.tenant_user.repositories.save_tenant_user_repository import (
    SaveTenantUserRepository,
)
from src.modules.tenant_user.services.update_tenant_user_service import (
    UpdateTenantUserService,
)
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.shared.schemas.tenant_user_schemas import (
    TenantUserSchema,
    UpdateTenantUserRequestSchema,
)

router = APIRouter(tags=["users"])


@router.patch(
    "/users/{user_id}",
    response_model=TenantUserSchema,
    status_code=status.HTTP_200_OK,
)
async def update_user(
    user_id: str,
    request: UpdateTenantUserRequestSchema,
    principal: TenantPrincipalSchema = Depends(require_permission(Module.USERS, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> TenantUserSchema:
    update_tenant_user_service = UpdateTenantUserService(
        FindTenantUserRepository(session),
        SaveTenantUserRepository(session),
    )
    return await update_tenant_user_service.execute(
        principal.tenant_id, user_id, request, grantor=principal
    )
