from src.shared.schemas.api_schema import ApiSchema


class FloorPlanSchema(ApiSchema):
    left: float
    top: float
    width: float
    height: float
