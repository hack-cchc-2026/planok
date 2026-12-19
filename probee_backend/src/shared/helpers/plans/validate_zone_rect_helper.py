from src.core.exceptions.bad_request_exception import BadRequestException
from src.shared.constants.plan_sheet_constants import ZONE_OUTSIDE_MESSAGE
from src.shared.schemas.floor_plan_schema import FloorPlanSchema

# Margen para redondeos del navegador al arrastrar hasta el borde.
TOLERANCE = 0.5


def validate_zone_rect(name: str, rect: FloorPlanSchema) -> None:
    """El rectángulo va en porcentaje de la lámina: debe tener tamaño y caber dentro de ella."""
    inside = (
        rect.width > 0
        and rect.height > 0
        and rect.left >= -TOLERANCE
        and rect.top >= -TOLERANCE
        and rect.left + rect.width <= 100 + TOLERANCE
        and rect.top + rect.height <= 100 + TOLERANCE
    )
    if not inside:
        raise BadRequestException(ZONE_OUTSIDE_MESSAGE.format(name=name), "zones")
