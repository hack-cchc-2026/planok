from datetime import date

from src.shared.schemas.api_schema import ApiSchema


class WorkItemSchema(ApiSchema):
    id: str
    zone_id: str
    name: str
    weight_pct: int
    planned_date: date
    criteria: list[str]
