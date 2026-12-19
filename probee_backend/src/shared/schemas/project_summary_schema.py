from datetime import date

from src.shared.enums.project_status_enum import ProjectStatus
from src.shared.schemas.api_schema import ApiSchema


class ProjectSummarySchema(ApiSchema):
    id: str
    name: str
    status: ProjectStatus
    cutoff_date: date | None = None
