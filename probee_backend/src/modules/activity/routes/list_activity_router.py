from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.get_current_tenant_user_guard import get_current_tenant_user
from src.modules.activity.repositories.list_activity_repository import ListActivityRepository
from src.modules.activity.services.list_activity_service import ListActivityService
from src.shared.enums.activity_channel_enum import ActivityChannel
from src.shared.schemas.activity_schemas import ActivitySchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["activity"])


@router.get("/activity", response_model=list[ActivitySchema], status_code=status.HTTP_200_OK)
async def list_activity(
    user_id: str | None = Query(default=None, alias="userId"),
    channel: ActivityChannel | None = Query(default=None),
    before_id: int | None = Query(default=None, alias="before"),
    limit: int = Query(default=50, ge=1, le=200),
    principal: TenantPrincipalSchema = Depends(get_current_tenant_user),
    session: AsyncSession = Depends(get_session),
) -> list[ActivitySchema]:
    return await ListActivityService(ListActivityRepository(session)).execute(
        principal.tenant_id,
        user_id,
        channel.value if channel else None,
        before_id,
        limit,
        viewer=principal,
    )
