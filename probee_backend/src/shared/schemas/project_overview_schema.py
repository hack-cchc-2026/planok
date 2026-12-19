from datetime import date

from src.shared.schemas.api_schema import ApiSchema
from src.shared.schemas.project_schema import ProjectSchema
from src.shared.schemas.work_item_schema import WorkItemSchema
from src.shared.schemas.zone_schema import ZoneSchema


class ProjectOverviewSchema(ApiSchema):
    project: ProjectSchema
    # Fecha de trabajo: la fecha de corte o, sin ella, hoy en Chile.
    today: date
    zones: list[ZoneSchema]
    work_items: list[WorkItemSchema]
