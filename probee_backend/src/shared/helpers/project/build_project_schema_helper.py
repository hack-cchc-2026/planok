from src.modules.project.models.project_model import Project
from src.shared.enums.payment_mode_enum import PaymentMode
from src.shared.enums.project_status_enum import ProjectStatus
from src.shared.helpers.project.locate_project_helper import is_geofence_set
from src.shared.schemas.geofence_schema import GeofenceSchema
from src.shared.schemas.project_contract_schema import ProjectContractSchema
from src.shared.schemas.project_schema import ProjectSchema


def build_project_schema(project: Project) -> ProjectSchema:
    return ProjectSchema(
        id=project.id,
        name=project.name,
        status=ProjectStatus(project.status),
        cutoff_date=project.cutoff_date,
        address=project.address,
        start_date=project.start_date,
        end_date=project.end_date,
        geofence=GeofenceSchema(
            lat=project.geofence_lat,
            lon=project.geofence_lon,
            radius_m=project.geofence_radius_m,
        ),
        contract=ProjectContractSchema(
            owner_name=project.owner_name,
            contractor_name=project.contractor_name,
            contract_mode=project.contract_mode,
            retention_pct=project.retention_pct,
            currency=project.currency,
            uf_value=project.uf_value,
            vat_pct=project.vat_pct,
            overhead_pct=project.overhead_pct,
            profit_pct=project.profit_pct,
        ),
        payment_mode=PaymentMode(getattr(project, "payment_mode", None) or PaymentMode.MILESTONE.value),
        has_geofence=is_geofence_set(project.geofence_lat, project.geofence_lon),
        geofence_source=getattr(project, "geofence_source", None),
        geofence_label=getattr(project, "geofence_label", None),
    )
