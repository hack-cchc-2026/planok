from src.modules.project.models.project_model import Project
from src.shared.enums.project_status_enum import ProjectStatus
from src.shared.schemas.geofence_schema import GeofenceSchema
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
    )
