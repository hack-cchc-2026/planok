from datetime import date

from src.shared.schemas.api_schema import ApiSchema
from src.shared.schemas.geofence_schema import GeofenceSchema


class ProjectSchema(ApiSchema):
    id: str
    name: str
    simulated_today: date
    geofence: GeofenceSchema
