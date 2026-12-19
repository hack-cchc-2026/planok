from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.activity.models.activity_log_model import ActivityLog


class ListActivityRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(
        self,
        tenant_id: str,
        user_id: str | None,
        channel: str | None,
        before_id: int | None,
        limit: int,
    ) -> list[ActivityLog]:
        query = select(ActivityLog).where(ActivityLog.tenant_id == tenant_id)
        if user_id is not None:
            query = query.where(ActivityLog.user_id == user_id)
        if channel is not None:
            query = query.where(ActivityLog.channel == channel)
        if before_id is not None:
            query = query.where(ActivityLog.id < before_id)
        result = await self.session.execute(query.order_by(ActivityLog.id.desc()).limit(limit))
        return list(result.scalars().all())
