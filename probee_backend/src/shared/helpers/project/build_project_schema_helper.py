from src.modules.project.models.project_model import Project
from src.shared.schemas.geofence_schema import GeofenceSchema
from src.shared.schemas.project_schema import ProjectSchema


def build_project_schema(project: Project) -> ProjectSchema:
    return ProjectSchema(
        id=project.id,
        name=project.name,
        simulated_today=project.simulated_today,
        geofence=GeofenceSchema(
            lat=project.geofence_lat,
            lon=project.geofence_lon,
            radius_m=project.geofence_radius_m,
        ),
    )
