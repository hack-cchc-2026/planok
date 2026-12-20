from datetime import date

from src.shared.enums.payment_mode_enum import PaymentMode
from src.shared.enums.project_status_enum import ProjectStatus
from src.shared.schemas.api_schema import ApiSchema
from src.shared.schemas.geofence_schema import GeofenceSchema
from src.shared.schemas.project_contract_schema import ProjectContractSchema


class ProjectSchema(ApiSchema):
    id: str
    name: str
    status: ProjectStatus = ProjectStatus.ACTIVE
    # Sin fecha de corte, el proyecto trabaja con la fecha de hoy en Chile (resolve_project_today).
    cutoff_date: date | None = None
    address: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    geofence: GeofenceSchema
    contract: ProjectContractSchema = ProjectContractSchema()
    payment_mode: PaymentMode = PaymentMode.MILESTONE
    # La obra está ubicada (geocerca con centro real) y desde dónde: "address" (su dirección) o "manual".
    has_geofence: bool = False
    geofence_source: str | None = None
    geofence_label: str | None = None
