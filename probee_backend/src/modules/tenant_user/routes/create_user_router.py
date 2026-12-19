from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_permission_guard import require_permission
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
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.shared.schemas.tenant_user_schemas import (
    CreateTenantUserRequestSchema,
    TenantUserSchema,
)

router = APIRouter(tags=["users"])


@router.post(
    "/users",
    response_model=TenantUserSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_user(
    request: CreateTenantUserRequestSchema,
    principal: TenantPrincipalSchema = Depends(require_permission(Module.USERS, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> TenantUserSchema:
    create_tenant_user_service = CreateTenantUserService(
        FindTenantRepository(session),
        FindTenantUserByEmailRepository(session),
        SaveTenantUserRepository(session),
    )
    return await create_tenant_user_service.execute(
        principal.tenant_id,
        request,
        datetime.now(timezone.utc),
        grantor=principal,
    )
