from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.get_current_platform_admin_guard import get_current_platform_admin
from src.modules.seed.repositories.replace_seed_data_repository import (
    ReplaceSeedDataRepository,
)
from src.modules.seed.services.load_seed_service import LoadSeedService
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.modules.tenant.services.load_tenant_demo_data_service import (
    LoadTenantDemoDataService,
)
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema

router = APIRouter(tags=["platform"])


@router.post(
    "/platform/tenants/{tenant_id}/demo-data",
    status_code=status.HTTP_204_NO_CONTENT,
)
async def load_tenant_demo_data(
    tenant_id: str,
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
    session: AsyncSession = Depends(get_session),
) -> None:
    load_tenant_demo_data_service = LoadTenantDemoDataService(
        FindTenantRepository(session),
        LoadSeedService(ReplaceSeedDataRepository(session)),
    )
    await load_tenant_demo_data_service.execute(tenant_id)
