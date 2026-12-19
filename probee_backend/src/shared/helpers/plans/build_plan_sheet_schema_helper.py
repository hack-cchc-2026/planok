from datetime import datetime

from src.modules.project.models.plan_sheet_model import PlanSheet
from src.modules.project.models.sheet_layer_model import SheetLayer
from src.modules.project.models.zone_model import Zone
from src.shared.helpers.files.build_stored_file_schema_helper import build_file_url
from src.shared.schemas.plan_sheet_schemas import PlanSheetSchema, ProposedZoneSchema, SheetLayerSchema
from src.shared.schemas.zone_schema import ZoneSchema


def build_sheet_layer_schema(layer: SheetLayer, now: datetime) -> SheetLayerSchema:
    return SheetLayerSchema(
        id=layer.id,
        name=layer.name,
        discipline=layer.discipline,
        image_url=build_file_url(layer.tenant_id, layer.image_file_id, now),
        width=layer.width,
        height=layer.height,
    )


def build_plan_sheet_schema(
    sheet: PlanSheet,
    layers: list[SheetLayer],
    zones: list[Zone],
    now: datetime,
) -> PlanSheetSchema:
    """La lámina con sus capas y recintos; las imágenes van con enlaces firmados y temporales."""
    return PlanSheetSchema(
        id=sheet.id,
        name=sheet.name,
        code=sheet.code,
        levels=sorted(sheet.levels or []),
        image_url=build_file_url(sheet.tenant_id, sheet.image_file_id, now),
        width=sheet.width,
        height=sheet.height,
        source_file_id=sheet.source_file_id,
        source_page=sheet.source_page,
        layers=[build_sheet_layer_schema(layer, now) for layer in layers if layer.sheet_id == sheet.id],
        # Por nombre: "DEPTO X01" antes que "DEPTO X02", sin importar el orden en que se dibujaron.
        zones=[
            ZoneSchema.model_validate(zone)
            for zone in sorted(zones, key=lambda zone: zone.name)
            if zone.sheet_id == sheet.id
        ],
        proposed_zones=[ProposedZoneSchema.model_validate(zone) for zone in sheet.proposed_zones or []],
    )
