from src.shared.schemas.api_schema import ApiSchema


class ArrangePlanResultSchema(ApiSchema):
    """Qué se hizo con el plano y las partidas al guardar la importación."""

    sheet_id: str | None = None
    zones: int = 0
    # Capas de especialidad que se agregaron a la lámina desde los documentos cargados.
    layers: int = 0
    work_items: int = 0
    # Partidas que quedaron con recinto (por reglas o por el modelo) y cuántas fueron por el modelo.
    assigned: int = 0
    assigned_by_model: int = 0
    unassigned: int = 0
    # Partidas a las que el modelo les redactó criterios de calidad.
    work_items_with_new_criteria: int = 0
    used_model: bool = False
    warnings: list[str] = []
