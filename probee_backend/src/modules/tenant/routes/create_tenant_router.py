from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.get_current_platform_admin_guard import get_current_platform_admin
from src.modules.seed.repositories.replace_seed_data_repository import (
    ReplaceSeedDataRepository,
)
from src.modules.seed.services.load_seed_service import LoadSeedService
from src.modules.tenant.repositories.find_tenant_by_slug_repository import (
    FindTenantBySlugRepository,
)
from src.modules.tenant.repositories.save_tenant_repository import SaveTenantRepository
from src.modules.tenant.services.create_tenant_service import CreateTenantService
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema
from src.shared.schemas.tenant_schemas import CreateTenantRequestSchema, TenantSchema

router = APIRouter(tags=["platform"])


@router.post(
    "/platform/tenants",
    response_model=TenantSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_tenant(
    request: CreateTenantRequestSchema,
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
    session: AsyncSession = Depends(get_session),
) -> TenantSchema:
    create_tenant_service = CreateTenantService(
        FindTenantBySlugRepository(session),
        SaveTenantRepository(session),
        LoadSeedService(ReplaceSeedDataRepository(session)),
    )
    return await create_tenant_service.execute(request, datetime.now(timezone.utc))
