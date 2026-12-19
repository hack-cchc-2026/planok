from dataclasses import dataclass, field


@dataclass(frozen=True)
class RenderedSheet:
    """Imagen PNG de una lámina, lista para guardar, y los recintos que se pudieron leer del dibujo."""

    png: bytes
    width: int
    height: int
    # [{"name": str, "floorPlan": {"left", "top", "width", "height"}}] en porcentaje de la imagen.
    proposed_zones: list[dict] = field(default_factory=list)
    # Encuadre del dibujo DXF [min_x, min_y, max_x, max_y]: las capas DXF de la lámina se dibujan con él.
    frame: list[float] | None = None
