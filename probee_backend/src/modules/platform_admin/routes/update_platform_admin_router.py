from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.get_current_platform_admin_guard import get_current_platform_admin
from src.modules.platform_admin.repositories.find_platform_admin_repository import (
    FindPlatformAdminRepository,
)
from src.modules.platform_admin.repositories.save_platform_admin_repository import (
    SavePlatformAdminRepository,
)
from src.modules.platform_admin.services.update_platform_admin_service import (
    UpdatePlatformAdminService,
)
from src.shared.schemas.platform_admin_schemas import (
    PlatformAdminSchema,
    UpdatePlatformAdminRequestSchema,
)
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema

router = APIRouter(tags=["platform"])


@router.patch(
    "/platform/admins/{admin_id}",
    response_model=PlatformAdminSchema,
    status_code=status.HTTP_200_OK,
)
async def update_platform_admin(
    admin_id: str,
    request: UpdatePlatformAdminRequestSchema,
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
    session: AsyncSession = Depends(get_session),
) -> PlatformAdminSchema:
    update_platform_admin_service = UpdatePlatformAdminService(
        FindPlatformAdminRepository(session),
        SavePlatformAdminRepository(session),
    )
    return await update_platform_admin_service.execute(admin_id, request, principal.admin_id)
