from datetime import datetime

from pydantic import BaseModel

from src.shared.enums.activity_channel_enum import ActivityChannel
from src.shared.enums.activity_status_enum import ActivityStatus
from src.shared.schemas.api_schema import ApiSchema


class ActivityEntrySchema(BaseModel):
    """Lo que se quiere registrar. user_id puede faltar (por ejemplo, un ingreso fallido)."""

    tenant_id: str
    user_id: str | None
    user_name: str
    user_email: str
    channel: ActivityChannel
    action: str
    module: str | None = None
    summary: str
    status: ActivityStatus = ActivityStatus.SUCCESS
    details: dict = {}


class ActivitySchema(ApiSchema):
    id: int
    user_id: str | None
    user_name: str
    user_email: str
    channel: str
    action: str
    module: str | None
    summary: str
    status: str
    details: dict
    created_at: datetime
