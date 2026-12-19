from src.shared.schemas.api_schema import ApiSchema


class GeofenceSchema(ApiSchema):
    lat: float
    lon: float
    radius_m: float
