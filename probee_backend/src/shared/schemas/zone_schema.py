from src.shared.schemas.api_schema import ApiSchema
from src.shared.schemas.floor_plan_schema import FloorPlanSchema


class ZoneSchema(ApiSchema):
    id: str
    name: str
    floor_plan: FloorPlanSchema
