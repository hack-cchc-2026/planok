import unicodedata

from src.shared.enums.layer_discipline_enum import LayerDiscipline

_KEYWORDS: tuple[tuple[LayerDiscipline, tuple[str, ...]], ...] = (
    (LayerDiscipline.ELECTRICAL, ("electric", "elec", "ilumin", "tablero", "alumbrado", "enchufe")),
    (LayerDiscipline.PLUMBING, ("sanitar", "plumb", "alcantarill", "agua", "artefacto", "sanit")),
    (LayerDiscipline.STRUCTURE, ("estructur", "fundacion", "losa", "hormigon", "armadura")),
)


def _normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text.lower())
    return "".join(char for char in decomposed if unicodedata.category(char) != "Mn")


def infer_layer_discipline(filename: str) -> LayerDiscipline:
    """Disciplina de una capa de especialidad según el nombre del archivo; «otra» si no se reconoce."""
    name = _normalize(filename)
    for discipline, words in _KEYWORDS:
        if any(word in name for word in words):
            return discipline
    return LayerDiscipline.OTHER
