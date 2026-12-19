from datetime import date

from src.shared.schemas.api_schema import ApiSchema


class LateWorkItemSchema(ApiSchema):
    work_item_id: str
    zone_id: str | None = None
    name: str
    planned_date: date
    days_late: int
