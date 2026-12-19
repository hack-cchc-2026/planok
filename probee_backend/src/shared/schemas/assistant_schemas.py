from datetime import date, datetime

from src.shared.enums.project_status_enum import ProjectStatus
from src.shared.schemas.api_schema import ApiSchema


class AssistantAttachmentSchema(ApiSchema):
    file_id: str
    filename: str
    kind: str
    url: str | None = None


class AssistantToolCallSchema(ApiSchema):
    tool_use_id: str
    name: str
    title: str
    status: str


class AssistantMessageSchema(ApiSchema):
    id: int
    role: str
    text: str
    attachments: list[AssistantAttachmentSchema] = []
    tool_calls: list[AssistantToolCallSchema] = []
    created_at: datetime


class AssistantConversationSummarySchema(ApiSchema):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime


class AssistantConversationSchema(AssistantConversationSummarySchema):
    messages: list[AssistantMessageSchema]


class AssistantStatusSchema(ApiSchema):
    is_available: bool
    can_write: bool
    model: str | None
    accepted_files: list[str]


class AssistantProjectSchema(ApiSchema):
    """Proyecto que el asistente puede nombrar en sus instrucciones."""

    id: str
    name: str
    status: ProjectStatus
    cutoff_date: date | None = None
    today: date
    is_default: bool = False
