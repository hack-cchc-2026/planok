from datetime import date

from src.shared.enums.work_item_kind_enum import WorkItemKind
from src.shared.schemas.api_schema import ApiSchema


class WorkItemSchema(ApiSchema):
    id: str
    # Sin recinto: partida importada de un proyecto que aún no tiene plano dibujado.
    zone_id: str | None = None
    name: str
    weight_bp: int
    planned_date: date
    criteria: list[str]
    edt_code: str | None = None
    chapter: str | None = None
    level: int | None = None
    planned_start: date | None = None
    declared_pct: float | None = None
    kind: WorkItemKind = WorkItemKind.PAYMENT
    source: str | None = None
