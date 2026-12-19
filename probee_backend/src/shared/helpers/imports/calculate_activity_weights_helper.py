from collections.abc import Mapping, Sequence

from src.shared.helpers.imports.allocate_largest_remainder_helper import allocate_largest_remainder


def calculate_activity_weights(
    activities: Sequence[tuple[str | None, float]],
    chapter_costs: Mapping[str, float],
) -> list[int]:
    """Peso en puntos base de cada actividad, que suman exactamente 10.000.

    `activities` trae (capítulo, duración) de cada actividad de pago; una actividad sin capítulo
    (None) pesa 0. El costo directo de cada capítulo se reparte entre sus actividades según su
    duración (si todas duran 0, en partes iguales). Un capítulo sin actividades no reparte su costo.
    """
    durations_by_chapter: dict[str, list[float]] = {}
    for chapter, duration in activities:
        if chapter is not None:
            durations_by_chapter.setdefault(chapter, []).append(max(duration, 0.0))

    shares = []
    for chapter, duration in activities:
        if chapter is None or chapter_costs.get(chapter, 0.0) <= 0:
            shares.append(0.0)
            continue
        chapter_durations = durations_by_chapter[chapter]
        total_duration = sum(chapter_durations)
        portion = duration / total_duration if total_duration > 0 else 1 / len(chapter_durations)
        shares.append(chapter_costs[chapter] * portion)

    return allocate_largest_remainder(shares)
