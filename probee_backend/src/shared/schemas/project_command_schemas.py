from datetime import date

from pydantic import Field

from src.shared.constants.project_constants import MAX_PROJECT_ADDRESS_LENGTH, MAX_PROJECT_NAME_LENGTH
from src.shared.enums.payment_mode_enum import PaymentMode
from src.shared.enums.project_status_enum import ProjectStatus
from src.shared.schemas.api_schema import ApiSchema
from src.shared.schemas.geofence_schema import GeofenceSchema


class CreateProjectSchema(ApiSchema):
    name: str = Field(min_length=1, max_length=MAX_PROJECT_NAME_LENGTH)
    address: str | None = Field(default=None, max_length=MAX_PROJECT_ADDRESS_LENGTH)
    start_date: date | None = None
    end_date: date | None = None


class UpdateProjectSchema(ApiSchema):
    """Cambios parciales: solo se aplican los campos enviados. Un campo opcional en null se borra."""

    name: str | None = Field(default=None, min_length=1, max_length=MAX_PROJECT_NAME_LENGTH)
    address: str | None = Field(default=None, max_length=MAX_PROJECT_ADDRESS_LENGTH)
    start_date: date | None = None
    end_date: date | None = None
    cutoff_date: date | None = None
    geofence: GeofenceSchema | None = None
    status: ProjectStatus | None = None
    # Cambiarlo exige budget:write y solo se puede mientras el proyecto no tenga estados de pago.
    payment_mode: PaymentMode | None = None
