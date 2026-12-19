from src.shared.constants.report_constants import PERCENTAGE_SCALE


def calculate_percentage(part: int, total: int) -> int:
    if total == 0:
        return 0
    return (2 * PERCENTAGE_SCALE * part + total) // (2 * total)
