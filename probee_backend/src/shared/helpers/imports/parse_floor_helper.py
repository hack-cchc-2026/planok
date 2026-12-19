import re
import unicodedata

_ORDINALS = {
    "primer": 1, "primero": 1, "segundo": 2, "tercer": 3, "tercero": 3, "cuarto": 4, "quinto": 5,
    "sexto": 6, "septimo": 7, "octavo": 8, "noveno": 9, "decimo": 10,
}
_FLOOR = re.compile(r"\b(?:piso|nivel|planta)\s*(-?\s*\d+)")
_NUMBER_BEFORE_FLOOR = re.compile(r"\b(\d+)\s*(?:er|do|ro|to|vo|no|mo|o)?\s*piso\b")
_ORDINAL_FLOOR = re.compile(r"\b(" + "|".join(_ORDINALS) + r")\s*piso\b")
_BASEMENT = re.compile(r"\b(?:subterraneo|sotano)\s*(-?\s*\d+)?")


def parse_floor(name: str) -> int | None:
    """Piso que nombra una actividad ("Tabiquería piso 5" → 5, "Losa nivel -2" → -2, "subterráneo" → -1).

    Sin piso devuelve None: la actividad es global del proyecto.
    """
    # Como normalize_text, pero conserva el signo menos de "nivel -2".
    plain = unicodedata.normalize("NFD", name).encode("ascii", "ignore").decode("ascii").lower()
    text = re.sub(r"[^a-z0-9-]+", " ", plain)

    basement = _BASEMENT.search(text)
    if basement:
        number = basement.group(1)
        return -abs(int(number.replace(" ", ""))) if number else -1

    floor = _FLOOR.search(text)
    if floor:
        return int(floor.group(1).replace(" ", ""))

    numbered = _NUMBER_BEFORE_FLOOR.search(text)
    if numbered:
        return int(numbered.group(1))

    ordinal = _ORDINAL_FLOOR.search(text)
    if ordinal:
        return _ORDINALS[ordinal.group(1)]

    return None
