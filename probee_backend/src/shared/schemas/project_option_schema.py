from src.shared.enums.project_status_enum import ProjectStatus
from src.shared.schemas.api_schema import ApiSchema


class ProjectOptionSchema(ApiSchema):
    id: str
    name: str
    status: ProjectStatus
