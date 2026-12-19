from src.shared.enums.work_item_status_enum import WorkItemStatus
from src.shared.enums.zone_tone_enum import ZoneTone


def calculate_zone_tone(statuses: list[WorkItemStatus]) -> ZoneTone:
    if WorkItemStatus.LATE in statuses:
        return ZoneTone.RED
    if WorkItemStatus.OBSERVED in statuses or WorkItemStatus.IN_REVIEW in statuses:
        return ZoneTone.YELLOW
    if WorkItemStatus.COMPLETED in statuses:
        return ZoneTone.GREEN
    return ZoneTone.GRAY
