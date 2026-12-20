from datetime import date

from src.shared.enums.payment_mode_enum import PaymentMode
from src.shared.enums.project_status_enum import ProjectStatus
from src.shared.schemas.api_schema import ApiSchema


class ProjectSummarySchema(ApiSchema):
    """Proyecto en la lista de la organización, con lo necesario para su tarjeta."""

    id: str
    name: str
    status: ProjectStatus
    cutoff_date: date | None = None
    address: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    # Fecha de trabajo: la de corte o la de hoy en Chile.
    today: date | None = None
    work_item_count: int = 0
    actual_progress: float = 0.0
    planned_progress: float = 0.0
    payment_mode: PaymentMode = PaymentMode.MILESTONE
    # La obra está ubicada (geocerca con centro real) y desde dónde: "address" (su dirección) o "manual".
    has_geofence: bool = False
    geofence_source: str | None = None
    geofence_label: str | None = None
