from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.get_current_platform_admin_guard import get_current_platform_admin
from src.modules.platform_admin.repositories.list_platform_admins_repository import (
    ListPlatformAdminsRepository,
)
from src.modules.platform_admin.services.list_platform_admins_service import (
    ListPlatformAdminsService,
)
from src.shared.schemas.platform_admin_schemas import PlatformAdminSchema
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema

router = APIRouter(tags=["platform"])


@router.get(
    "/platform/admins",
    response_model=list[PlatformAdminSchema],
    status_code=status.HTTP_200_OK,
)
async def list_platform_admins(
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
    session: AsyncSession = Depends(get_session),
) -> list[PlatformAdminSchema]:
    return await ListPlatformAdminsService(ListPlatformAdminsRepository(session)).execute()
