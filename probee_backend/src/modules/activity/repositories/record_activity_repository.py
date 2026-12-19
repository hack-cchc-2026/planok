from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.activity.models.activity_log_model import ActivityLog
from src.shared.helpers.activity.sanitize_activity_details_helper import sanitize_activity_details
from src.shared.schemas.activity_schemas import ActivityEntrySchema


class RecordActivityRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def execute(self, entry: ActivityEntrySchema, now: datetime) -> None:
        self.session.add(
            ActivityLog(
                tenant_id=entry.tenant_id,
                user_id=entry.user_id,
                user_name=entry.user_name[:80],
                user_email=entry.user_email[:254],
                channel=entry.channel.value,
                action=entry.action[:80],
                module=entry.module,
                summary=entry.summary[:300],
                status=entry.status.value,
                details=sanitize_activity_details(entry.details),
                created_at=now,
            )
        )
        await self.session.commit()
