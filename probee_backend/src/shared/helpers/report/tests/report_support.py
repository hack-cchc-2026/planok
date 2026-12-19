from datetime import date

from src.shared.helpers.rules.tests.rules_support import build_work_item
from src.shared.schemas.floor_plan_schema import FloorPlanSchema
from src.shared.schemas.zone_schema import ZoneSchema


def build_zone(zone_id: str = "z-1", name: str = "Zone one") -> ZoneSchema:
    return ZoneSchema(
        id=zone_id,
        name=name,
        floor_plan=FloorPlanSchema(left=0, top=0, width=10, height=10),
    )


def build_zone_work_item(work_item_id: str, zone_id: str, weight: int, planned_date: date):
    work_item = build_work_item(work_item_id, weight, planned_date)
    return work_item.model_copy(update={"zone_id": zone_id})
