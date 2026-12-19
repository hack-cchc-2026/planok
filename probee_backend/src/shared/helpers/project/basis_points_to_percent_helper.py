from src.shared.constants.project_constants import BASIS_POINTS_PER_PERCENT


def basis_points_to_percent(basis_points: int) -> float:
    """Convierte centésimas de punto a porcentaje con dos decimales (2.700 → 27.0, 3.333 → 33.33)."""
    return basis_points / BASIS_POINTS_PER_PERCENT
