from datetime import date

from pydantic import Field

from src.shared.constants.project_constants import MAX_PROJECT_NAME_LENGTH
from src.shared.enums.project_status_enum import ProjectStatus
from src.shared.schemas.api_schema import ApiSchema
from src.shared.schemas.geofence_schema import GeofenceSchema


class CreateProjectSchema(ApiSchema):
    name: str = Field(min_length=1, max_length=MAX_PROJECT_NAME_LENGTH)


class UpdateProjectSchema(ApiSchema):
    """Cambios parciales: solo se aplican los campos enviados. cutoffDate en null quita la fecha de corte."""

    name: str | None = Field(default=None, min_length=1, max_length=MAX_PROJECT_NAME_LENGTH)
    cutoff_date: date | None = None
    geofence: GeofenceSchema | None = None
    status: ProjectStatus | None = None
