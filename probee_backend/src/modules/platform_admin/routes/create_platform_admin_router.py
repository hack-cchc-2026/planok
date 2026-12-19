from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.get_current_platform_admin_guard import get_current_platform_admin
from src.modules.platform_admin.repositories.find_platform_admin_by_email_repository import (
    FindPlatformAdminByEmailRepository,
)
from src.modules.platform_admin.repositories.save_platform_admin_repository import (
    SavePlatformAdminRepository,
)
from src.modules.platform_admin.services.create_platform_admin_service import (
    CreatePlatformAdminService,
)
from src.shared.schemas.platform_admin_schemas import (
    CreatePlatformAdminRequestSchema,
    PlatformAdminSchema,
)
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema

router = APIRouter(tags=["platform"])


@router.post(
    "/platform/admins",
    response_model=PlatformAdminSchema,
    status_code=status.HTTP_201_CREATED,
)
async def create_platform_admin(
    request: CreatePlatformAdminRequestSchema,
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
    session: AsyncSession = Depends(get_session),
) -> PlatformAdminSchema:
    create_platform_admin_service = CreatePlatformAdminService(
        FindPlatformAdminByEmailRepository(session),
        SavePlatformAdminRepository(session),
    )
    return await create_platform_admin_service.execute(request, datetime.now(timezone.utc))
