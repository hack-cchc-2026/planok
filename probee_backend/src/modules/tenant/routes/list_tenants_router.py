from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.get_current_platform_admin_guard import get_current_platform_admin
from src.modules.tenant.repositories.list_tenants_repository import ListTenantsRepository
from src.modules.tenant.services.list_tenants_service import ListTenantsService
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema
from src.shared.schemas.tenant_schemas import TenantSchema

router = APIRouter(tags=["platform"])


@router.get(
    "/platform/tenants",
    response_model=list[TenantSchema],
    status_code=status.HTTP_200_OK,
)
async def list_tenants(
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
    session: AsyncSession = Depends(get_session),
) -> list[TenantSchema]:
    return await ListTenantsService(ListTenantsRepository(session)).execute()
