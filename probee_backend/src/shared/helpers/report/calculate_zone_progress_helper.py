from datetime import date

from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.helpers.report.calculate_percentage_helper import calculate_percentage
from src.shared.helpers.report.calculate_zone_tone_helper import calculate_zone_tone
from src.shared.schemas.report_zone_schema import ReportZoneSchema
from src.shared.schemas.work_item_schema import WorkItemSchema
from src.shared.schemas.zone_schema import ZoneSchema


def calculate_zone_progress(
    zones: list[ZoneSchema],
    work_items: list[WorkItemSchema],
    statuses: dict[str, WorkItemStatus],
    today: date,
) -> list[ReportZoneSchema]:
    zone_progress = []
    for zone in zones:
        zone_items = [item for item in work_items if item.zone_id == zone.id]
        zone_statuses = [statuses[item.id] for item in zone_items]
        total_weight = sum(item.weight_pct for item in zone_items)
        planned_weight = sum(item.weight_pct for item in zone_items if item.planned_date <= today)
        actual_weight = sum(
            item.weight_pct
            for item in zone_items
            if statuses[item.id] == WorkItemStatus.COMPLETED
        )
        zone_progress.append(
            ReportZoneSchema(
                zone_id=zone.id,
                name=zone.name,
                planned_pct=calculate_percentage(planned_weight, total_weight),
                actual_pct=calculate_percentage(actual_weight, total_weight),
                late_count=zone_statuses.count(WorkItemStatus.LATE),
                tone=calculate_zone_tone(zone_statuses),
            )
        )
    return zone_progress
