from src.shared.schemas.api_schema import ApiSchema
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.project_schema import ProjectSchema
from src.shared.schemas.work_item_schema import WorkItemSchema
from src.shared.schemas.zone_schema import ZoneSchema


class SeedDataSchema(ApiSchema):
    project: ProjectSchema
    zones: list[ZoneSchema]
    work_items: list[WorkItemSchema]
    evidences: list[EvidenceSchema]
