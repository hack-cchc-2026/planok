from dataclasses import dataclass, field


@dataclass(frozen=True)
class RenderedSheet:
    """Imagen PNG de una lámina, lista para guardar, y los recintos que se pudieron leer del dibujo."""

    png: bytes
    width: int
    height: int
    # [{"name": str, "floorPlan": {"left", "top", "width", "height"}}] en porcentaje de la imagen.
    proposed_zones: list[dict] = field(default_factory=list)
