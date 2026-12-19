from pydantic import Field

from src.shared.constants.plan_sheet_constants import MAX_LEVEL, MAX_SHEET_LEVELS, MAX_SHEET_ZONES, MIN_LEVEL
from src.shared.enums.layer_discipline_enum import LayerDiscipline
from src.shared.schemas.api_schema import ApiSchema
from src.shared.schemas.floor_plan_schema import FloorPlanSchema
from src.shared.schemas.zone_schema import ZoneSchema

Level = Field(ge=MIN_LEVEL, le=MAX_LEVEL)


class ProposedZoneSchema(ApiSchema):
    name: str
    floor_plan: FloorPlanSchema


class SheetLayerSchema(ApiSchema):
    id: str
    name: str
    discipline: LayerDiscipline
    image_url: str
    width: int
    height: int


class PlanSheetSchema(ApiSchema):
    id: str
    name: str
    code: str | None
    # Pisos que cubre la lámina; vacía si es una sola planta.
    levels: list[int]
    image_url: str
    width: int
    height: int
    source_file_id: str | None
    source_page: int | None
    layers: list[SheetLayerSchema]
    zones: list[ZoneSchema]
    proposed_zones: list[ProposedZoneSchema]


class UpdatePlanSheetSchema(ApiSchema):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    code: str | None = Field(default=None, max_length=30)
    levels: list[int] | None = Field(default=None, max_length=MAX_SHEET_LEVELS)


class SheetZoneInputSchema(ApiSchema):
    # Sin id es un recinto nuevo.
    id: str | None = Field(default=None, max_length=50)
    name: str = Field(min_length=1, max_length=100)
    floor_plan: FloorPlanSchema


class ReplaceSheetZonesSchema(ApiSchema):
    zones: list[SheetZoneInputSchema] = Field(max_length=MAX_SHEET_ZONES)


class AssignWorkItemZoneSchema(ApiSchema):
    # null quita el recinto: la partida vuelve a ser de todo su piso.
    zone_id: str | None = Field(default=None, max_length=50)
