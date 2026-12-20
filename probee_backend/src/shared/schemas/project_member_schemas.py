from datetime import datetime

from pydantic import Field

from src.shared.schemas.api_schema import ApiSchema


class ProjectMemberSchema(ApiSchema):
    """Persona que trabaja en un proyecto, con su empresa y sus permisos ahí."""

    user_id: str
    name: str
    email: str
    company: str | None = None
    is_active: bool
    # Los de la organización que aplican a proyectos (valen en todos), los dados en este proyecto y la suma.
    organization_permissions: dict[str, list[str]]
    project_permissions: dict[str, list[str]]
    permissions: dict[str, list[str]]
    granted_by: str | None = None
    granted_at: datetime | None = None


class ReplaceProjectMemberRequestSchema(ApiSchema):
    user_id: str = Field(min_length=1, max_length=36)
    permissions: dict[str, list[str]]
