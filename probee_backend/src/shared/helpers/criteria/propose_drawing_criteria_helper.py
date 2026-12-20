"""Criterios de revisión por reglas, desde el resumen por capa de un DXF. Sin modelo y deterministas.

Las capas se reconocen por su nombre (EL-TABL, EL-ALUMB, S-ARTEF, E-MURO…), como en la norma AIA que usan los
planos de especialidad. Los textos verificables en terreno llevan cantidades y códigos del plano.
"""

import re
from collections import Counter

from src.shared.enums.criteria_source_kind_enum import CriteriaSourceKind
from src.shared.enums.criterion_discipline_enum import CriterionDiscipline
from src.shared.helpers.criteria.criterion_draft import CriteriaTarget, CriterionDraft
from src.shared.helpers.criteria.spanish_list_helper import code_sort_key, describe_codes, join_spanish
from src.shared.helpers.criteria.summarize_drawing_helper import DrawingSummary, LayerSummary

# Arquitectura (capas "A-"), marco y rótulo: ya están en la planta.
BASE_LAYER = re.compile(r"^A-|MARCO|R[ÓO]TULO|^0$|DEFPOINTS", re.IGNORECASE)
BOARDS = re.compile(r"TABL", re.IGNORECASE)
LIGHTING = re.compile(r"ALUMB|ILUM|LUMIN", re.IGNORECASE)
OUTLETS = re.compile(r"ENCH|TOMA", re.IGNORECASE)
CONDUITS = re.compile(r"CIRC|CANALIZ|DUCTO", re.IGNORECASE)
COLD_WATER = re.compile(r"FRIA|FRÍA|AP-?F\b", re.IGNORECASE)
HOT_WATER = re.compile(r"CAL(IENTE)?$|AP-?C\b|AP-CAL", re.IGNORECASE)
SEWER = re.compile(r"ALC|DESCARG", re.IGNORECASE)
FIXTURES = re.compile(r"ARTEF", re.IGNORECASE)
WALLS = re.compile(r"MURO", re.IGNORECASE)
SLABS = re.compile(r"LOSA", re.IGNORECASE)

BOARD_CODE = re.compile(r"^TD-?\d+$", re.IGNORECASE)
WALL_CODE = re.compile(r"^(M-?\d+)\b(?:.*?e\s*=\s*(\d+))?", re.IGNORECASE)
SLAB_CODE = re.compile(r"^(L-?\d+)\b(?:.*?e\s*=\s*(\d+)\s*cm)?", re.IGNORECASE)
CIRCUIT_CODE = re.compile(r"^C\d{1,2}$")
CONCRETE = re.compile(r"hormig[oó]n.*?\b(H\d{2})\b", re.IGNORECASE)
STEEL = re.compile(r"\b(A\d{3}-\d{3}H)\b")
LEVEL_NPT = re.compile(r"^(?:PISO|NIVEL)\s+(-?\d+)\s+NPT\s*([+\-−]?\s*\d+(?:,\d+)?)", re.IGNORECASE)
SHAFT = re.compile(r"^SH$", re.IGNORECASE)
# Abreviaturas de artefactos en los planos sanitarios.
FIXTURE_NAMES = {
    "WC": "inodoros",
    "LAV": "lavamanos",
    "DUCHA": "duchas",
    "TINA": "tinas",
    "LP": "lavaplatos",
    "LAVAD": "conexiones de lavadora",
    "CALEF": "calefones",
    "BID": "bidés",
}


def _own_layers(summary: DrawingSummary) -> list[LayerSummary]:
    return [layer for name, layer in summary.layers.items() if not BASE_LAYER.search(name)]


def _matching(layers: list[LayerSummary], pattern: re.Pattern) -> list[LayerSummary]:
    return [layer for layer in layers if pattern.search(layer.name) and sum(layer.counts.values())]


def _own_texts(layers: list[LayerSummary]) -> list[str]:
    return [text for layer in layers for text in layer.texts]


def _layer_ref(code: str, layers: list[LayerSummary]) -> str:
    return f"{code} · {', '.join(layer.name for layer in layers)}"


def _draft(text, discipline, code, layers, target) -> CriterionDraft:
    return CriterionDraft(text, discipline, CriteriaSourceKind.LAYER, _layer_ref(code, layers), target)


def _electrical(code: str, layers: list[LayerSummary]) -> list[CriterionDraft]:
    drafts = []
    electrical = CriterionDiscipline.ELECTRICAL
    target = CriteriaTarget.ELECTRICAL_INSTALLATIONS
    boards = _matching(layers, BOARDS)
    if boards:
        codes = [text.upper() for text in _own_texts(layers) if BOARD_CODE.match(text)]
        count = len(set(codes)) or sum(layer.symbols for layer in boards)
        named = f" {describe_codes(codes)}" if codes else ""
        if count:
            drafts.append(_draft(f"{count} tableros{named} instalados y rotulados según {code}", electrical, code, boards, target))
    for pattern, label in ((LIGHTING, "centros de alumbrado"), (OUTLETS, "enchufes")):
        found = _matching(layers, pattern)
        count = sum(layer.symbols for layer in found)
        if count:
            drafts.append(_draft(f"{count} {label} instalados según {code}", electrical, code, found, target))
    conduits = _matching(layers, CONDUITS)
    if conduits:
        drafts.append(_draft(f"Canalización embutida completa según {code}", electrical, code, conduits, target))
    return drafts


def _plumbing(code: str, layers: list[LayerSummary]) -> list[CriterionDraft]:
    drafts = []
    plumbing = CriterionDiscipline.PLUMBING
    installations = CriteriaTarget.PLUMBING_INSTALLATIONS
    cold, hot = _matching(layers, COLD_WATER), _matching(layers, HOT_WATER)
    if cold or hot:
        kinds = join_spanish([name for name, found in (("fría", cold), ("caliente", hot)) if found])
        drafts.append(_draft(f"Red de agua {kinds} instalada según {code}", plumbing, code, cold + hot, installations))
    sewer = _matching(layers, SEWER)
    if sewer:
        drafts.append(_draft(f"Descargas y alcantarillado instalados según {code}", plumbing, code, sewer, installations))
    fixtures = _matching(layers, FIXTURES)
    if fixtures:
        counts = Counter(text.upper() for text in _own_texts(fixtures) if text.upper() in FIXTURE_NAMES)
        total = sum(counts.values()) or sum(layer.symbols for layer in fixtures)
        detail = join_spanish([f"{count} {FIXTURE_NAMES[name]}" for name, count in counts.most_common()])
        if total:
            text = f"{total} artefactos sanitarios conectados según {code}" + (f": {detail}" if detail else "")
            drafts.append(_draft(text, plumbing, code, fixtures, CriteriaTarget.FIXTURES))
    shaft_layers = [layer for layer in layers if any(SHAFT.match(text) for text in layer.texts)]
    shafts = sum(1 for text in _own_texts(shaft_layers) if SHAFT.match(text))
    if shafts:
        with_meter = any("medidor" in text.lower() for text in _own_texts(layers))
        text = f"{shafts} shafts sanitarios" + (" con medidor de agua" if with_meter else "") + f" según {code}"
        drafts.append(_draft(text, plumbing, code, shaft_layers, installations))
    return drafts


def _thickness_list(codes: dict[str, str | None]) -> str:
    return join_spanish([f"{name} ({cm} cm)" if cm else name for name, cm in codes.items()])


def _structure(code: str, layers: list[LayerSummary]) -> list[CriterionDraft]:
    drafts = []
    structure = CriterionDiscipline.STRUCTURE
    walls = _matching(layers, WALLS)
    if walls:
        wall_codes: dict[str, str | None] = {}
        for text in sorted(_own_texts(layers), key=code_sort_key):
            match = WALL_CODE.match(text)
            if match:
                wall_codes.setdefault(match.group(1).upper(), match.group(2))
        wall_codes = dict(sorted(wall_codes.items(), key=lambda item: code_sort_key(item[0])))
        count = sum(layer.symbols for layer in walls)
        if wall_codes:
            text = f"Muros {_thickness_list(wall_codes)} según {code}"
        else:
            text = f"{count} muros estructurales según {code}" if count else ""
        if text:
            drafts.append(_draft(text, structure, code, walls, CriteriaTarget.WALLS))
    slabs = _matching(layers, SLABS)
    if slabs:
        slab_codes: dict[str, str | None] = {}
        for text in _own_texts(slabs):
            match = SLAB_CODE.match(text)
            if match:
                slab_codes.setdefault(match.group(1).upper(), match.group(2))
        if slab_codes:
            thicknesses = {cm for cm in slab_codes.values() if cm}
            thickness = f" de {thicknesses.pop()} cm" if len(thicknesses) == 1 else ""
            text = f"{len(slab_codes)} losas {describe_codes(list(slab_codes))}{thickness} según {code}"
            drafts.append(_draft(text, structure, code, slabs, CriteriaTarget.SLABS))
    notes = " ".join(_own_texts(layers))
    note_ref = f"{code} · notas"
    concrete = CONCRETE.search(notes)
    if concrete:
        drafts.append(
            CriterionDraft(f"Hormigón {concrete.group(1)} según {code}", structure, CriteriaSourceKind.LAYER, note_ref, CriteriaTarget.STRUCTURE)
        )
    steel = STEEL.search(notes)
    if steel:
        drafts.append(
            CriterionDraft(f"Acero de refuerzo {steel.group(1)} según {code}", structure, CriteriaSourceKind.LAYER, note_ref, CriteriaTarget.STRUCTURE)
        )
    return drafts


def propose_layer_criteria(code: str, summary: DrawingSummary) -> list[CriterionDraft]:
    """Criterios de una capa de especialidad (eléctrica, sanitaria o estructura), para cada piso de su lámina."""
    layers = _own_layers(summary)
    return _electrical(code, layers) + _plumbing(code, layers) + _structure(code, layers)


def propose_reference_criteria(code: str, summary: DrawingSummary) -> list[CriterionDraft]:
    """Criterios desde un plano de referencia: circuitos de un unilineal y niveles de piso de un corte."""
    drafts = []
    texts = summary.texts()
    circuits = [text for text in _own_texts(_own_layers(summary)) if CIRCUIT_CODE.match(text)]
    if len(set(circuits)) >= 2:
        single_line = any("unilineal" in text.lower() for text in texts)
        where = f"unilineal {code}" if single_line else code
        drafts.append(
            CriterionDraft(
                f"Circuitos {describe_codes(circuits)} rotulados en cada tablero según {where}",
                CriterionDiscipline.ELECTRICAL,
                CriteriaSourceKind.DOCUMENT,
                code,
                CriteriaTarget.ELECTRICAL_INSTALLATIONS,
            )
        )
        if any("30 mA" in text for text in texts):
            drafts.append(
                CriterionDraft(
                    f"Automáticos y diferenciales de 30 mA según el cuadro de cargas de {code}",
                    CriterionDiscipline.ELECTRICAL,
                    CriteriaSourceKind.DOCUMENT,
                    code,
                    CriteriaTarget.ELECTRICAL_INSTALLATIONS,
                )
            )
    for text in texts:
        match = LEVEL_NPT.match(text.strip())
        if match:
            npt = re.sub(r"\s+", "", match.group(2)).replace("−", "-")
            drafts.append(
                CriterionDraft(
                    f"Piso terminado a nivel NPT {npt} según {code}",
                    CriterionDiscipline.ARCHITECTURE,
                    CriteriaSourceKind.DOCUMENT,
                    code,
                    CriteriaTarget.FLOORS,
                    level=int(match.group(1)),
                )
            )
    return drafts
