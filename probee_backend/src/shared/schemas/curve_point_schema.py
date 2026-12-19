from datetime import date

from src.shared.schemas.api_schema import ApiSchema


class CurvePointSchema(ApiSchema):
    day: date
    planned: float
    actual: float
