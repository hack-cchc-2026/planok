"""Sugiere en qué recinto va cada partida, solo con reglas: palabras del nombre contra el nombre del recinto.

Cada recinto se reconoce como un tipo (hall, cabina, baños, bodega, platea, escenario, salidas) y cada tipo tiene
palabras que delatan sus partidas. Si el nombre de la partida contiene una palabra distintiva del recinto, pesa más.
Lo dudoso no se asigna: queda para el modelo o para una persona.
"""

from dataclasses import dataclass

from src.shared.enums.zone_match_confidence_enum import ZoneMatchConfidence
from src.shared.helpers.imports.normalize_text_helper import normalize_text

# Palabras que no distinguen un recinto de otro.
STOP_WORDS = frozenset({"sala", "recinto", "zona", "area", "de", "la", "el", "los", "las", "y", "del", "con", "en"})

# tipo → (palabras del nombre del recinto, palabras del nombre de la partida)
CONCEPTS: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "hall": (
        ("hall", "acceso", "ingreso", "recepcion", "lobby", "vestibulo"),
        ("hall", "acceso", "ingreso", "recepcion", "acreditacion", "lobby", "vestibulo", "mesón", "meson"),
    ),
    "cabina": (
        ("cabina", "control", "tecnica"),
        ("cabina", "consola", "audio", "video", "audiovisual", "control"),
    ),
    "banos": (
        ("bano", "banos", "sshh", "servicios higienicos", "wc"),
        ("bano", "banos", "sanitario", "sanitarios", "sanitaria", "wc", "lavamanos", "sshh", "artefactos"),
    ),
    "bodega": (("bodega", "almacen", "deposito"), ("bodega", "estanteria", "estanterias", "almacen")),
    "platea": (
        ("platea", "salon", "auditorio", "nave"),
        ("platea", "butaca", "butacas", "mesas", "sillas", "mobiliario", "alfombra", "difusores", "climatizacion", "salon"),
    ),
    "escenario": (
        ("escenario", "tarima", "estrado", "tablado"),
        ("escenario", "escenica", "escenicas", "escenico", "tarima", "estrado", "pantalla", "proyeccion", "proyector", "parlantes", "telon", "telones", "cortina", "escaleras laterales"),
    ),
    "salidas": (
        ("emergencia", "salida", "salidas", "evacuacion"),
        ("emergencia", "antipanico", "evacuacion", "salida", "salidas"),
    ),
}

DIRECT_WEIGHT = 3
CONCEPT_WEIGHT = 2
HIGH_SCORE = 3
MEDIUM_SCORE = 2


@dataclass(frozen=True)
class SuggestionWorkItem:
    id: str
    name: str


@dataclass(frozen=True)
class SuggestionZone:
    id: str
    name: str


@dataclass(frozen=True)
class ZoneSuggestion:
    work_item_id: str
    zone_id: str | None
    confidence: ZoneMatchConfidence
    reason: str


def _tokens(text: str) -> set[str]:
    return {token for token in normalize_text(text).split() if token not in STOP_WORDS}


def _contains(text: str, word: str) -> bool:
    normalized = normalize_text(word)
    return f" {normalized} " in f" {text} "


def _zone_concepts(zone: SuggestionZone) -> list[str]:
    name = normalize_text(zone.name)
    return [concept for concept, (zone_words, _) in CONCEPTS.items() if any(_contains(name, word) for word in zone_words)]


def _score(item: SuggestionWorkItem, zone: SuggestionZone) -> tuple[int, str]:
    name = normalize_text(item.name)
    score = 0
    reasons: list[str] = []
    shared = _tokens(zone.name) & _tokens(item.name)
    if shared:
        score += DIRECT_WEIGHT
        reasons.append(f"el nombre dice «{sorted(shared)[0]}»")
    for concept in _zone_concepts(zone):
        hits = [word for word in CONCEPTS[concept][1] if _contains(name, word)]
        if hits:
            score += CONCEPT_WEIGHT
            reasons.append(f"«{hits[0]}» corresponde a {zone.name.lower()}")
    return score, "; ".join(reasons)


def suggest_zone_assignments(items: list[SuggestionWorkItem], zones: list[SuggestionZone]) -> list[ZoneSuggestion]:
    """Una sugerencia por partida. Sin recinto cuando las reglas no alcanzan a decidir."""
    suggestions = []
    for item in items:
        scored = sorted(((*_score(item, zone), zone) for zone in zones), key=lambda entry: -entry[0])
        best = scored[0] if scored else None
        second_score = scored[1][0] if len(scored) > 1 else 0
        if best is None or best[0] < MEDIUM_SCORE or best[0] == second_score:
            suggestions.append(ZoneSuggestion(item.id, None, ZoneMatchConfidence.NONE, "Las reglas no alcanzan a decidir"))
            continue
        high = best[0] >= HIGH_SCORE and best[0] - second_score >= MEDIUM_SCORE
        confidence = ZoneMatchConfidence.HIGH if high else ZoneMatchConfidence.MEDIUM
        suggestions.append(ZoneSuggestion(item.id, best[2].id, confidence, best[1]))
    return suggestions
