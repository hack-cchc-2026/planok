from dataclasses import dataclass
from enum import StrEnum

from src.shared.enums.criteria_method_enum import CriteriaMethod
from src.shared.enums.criteria_source_kind_enum import CriteriaSourceKind
from src.shared.enums.criterion_discipline_enum import CriterionDiscipline


class CriteriaTarget(StrEnum):
    """Qué partida del piso revisa el criterio."""

    ELECTRICAL_INSTALLATIONS = "instalaciones_electricas"
    PLUMBING_INSTALLATIONS = "instalaciones_sanitarias"
    FIXTURES = "artefactos"
    WALLS = "muros"
    SLABS = "losas"
    STRUCTURE = "obra_gruesa"
    FLOORS = "pisos"


@dataclass(frozen=True)
class CriterionDraft:
    """Criterio propuesto antes de asignarlo a partidas."""

    text: str
    discipline: CriterionDiscipline
    source_kind: CriteriaSourceKind
    source_ref: str
    target: CriteriaTarget | None = None
    # Solo para este piso (un nivel del corte); None: todos los pisos de la lámina.
    level: int | None = None
    # Partida elegida por el modelo; las reglas usan target.
    work_item_id: str | None = None
    method: CriteriaMethod = CriteriaMethod.RULES
