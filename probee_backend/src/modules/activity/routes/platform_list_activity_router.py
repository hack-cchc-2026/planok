from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.get_current_platform_admin_guard import get_current_platform_admin
from src.modules.activity.repositories.list_activity_repository import ListActivityRepository
from src.modules.activity.services.list_activity_service import ListActivityService
from src.shared.enums.activity_channel_enum import ActivityChannel
from src.shared.schemas.activity_schemas import ActivitySchema
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema

router = APIRouter(tags=["platform"])


@router.get(
    "/platform/tenants/{tenant_id}/activity",
    response_model=list[ActivitySchema],
    status_code=status.HTTP_200_OK,
)
async def platform_list_activity(
    tenant_id: str,
    user_id: str | None = Query(default=None, alias="userId"),
    channel: ActivityChannel | None = Query(default=None),
    before_id: int | None = Query(default=None, alias="before"),
    limit: int = Query(default=50, ge=1, le=200),
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
    session: AsyncSession = Depends(get_session),
) -> list[ActivitySchema]:
    return await ListActivityService(ListActivityRepository(session)).execute(
        tenant_id, user_id, channel.value if channel else None, before_id, limit
    )
