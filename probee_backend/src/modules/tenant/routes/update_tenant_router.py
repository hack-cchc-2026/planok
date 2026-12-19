from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.get_current_platform_admin_guard import get_current_platform_admin
from src.modules.tenant.repositories.count_tenant_users_repository import (
    CountTenantUsersRepository,
)
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.modules.tenant.repositories.save_tenant_repository import SaveTenantRepository
from src.modules.tenant.services.update_tenant_service import UpdateTenantService
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema
from src.shared.schemas.tenant_schemas import TenantSchema, UpdateTenantRequestSchema

router = APIRouter(tags=["platform"])


@router.patch(
    "/platform/tenants/{tenant_id}",
    response_model=TenantSchema,
    status_code=status.HTTP_200_OK,
)
async def update_tenant(
    tenant_id: str,
    request: UpdateTenantRequestSchema,
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
    session: AsyncSession = Depends(get_session),
) -> TenantSchema:
    update_tenant_service = UpdateTenantService(
        FindTenantRepository(session),
        SaveTenantRepository(session),
        CountTenantUsersRepository(session),
    )
    return await update_tenant_service.execute(tenant_id, request)
