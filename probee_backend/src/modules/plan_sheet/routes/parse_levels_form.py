from src.core.exceptions.bad_request_exception import BadRequestException
from src.shared.constants.plan_sheet_constants import MAX_LEVEL, MAX_SHEET_LEVELS, MIN_LEVEL

LEVELS_MESSAGE = f"Los pisos van separados por comas, entre {MIN_LEVEL} y {MAX_LEVEL} (por ejemplo, 2,3,4 o -2,-1)"


def parse_levels_form(value: str) -> list[int]:
    """Pisos que llegan en el formulario como texto: "2,3,4" o "-2,-1". Vacío = sin piso."""
    parts = [part.strip() for part in value.split(",") if part.strip()]
    try:
        levels = [int(part) for part in parts]
    except ValueError as error:
        raise BadRequestException(LEVELS_MESSAGE, "levels") from error
    if len(levels) > MAX_SHEET_LEVELS or any(level < MIN_LEVEL or level > MAX_LEVEL for level in levels):
        raise BadRequestException(LEVELS_MESSAGE, "levels")
    return levels
