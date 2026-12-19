"""Dibuja un DXF como PNG con Pillow y propone recintos a partir de sus textos.

Sin modelo: el DXF trae coordenadas exactas. Para cada texto de recinto ("DEPTO X01 · 3D2B · 76,0 m²", "E01"):
1. Si cae dentro de la grilla de ejes (capa con "EJE"), se toma su celda y se extiende a las celdas vecinas
   mientras ningún muro (capa con "MURO") cierre ese lado. Así un departamento que cruza un eje sin muro
   queda completo.
2. Si no hay grilla, se toma la polilínea cerrada más chica que lo contiene (estacionamientos, bodegas).
"""

import io
import math
import re
from collections.abc import Iterator
from pathlib import Path

import ezdxf
from ezdxf import bbox, path
from ezdxf.recover import read as recover_read
from PIL import Image, ImageDraw, ImageFont

from src.shared.helpers.plans.render_pdf_page_helper import MAX_SIDE_PX
from src.shared.helpers.plans.rendered_sheet import RenderedSheet

MARGIN_PX = 40
MIN_FONT_PX = 9
FLATTEN_DISTANCE = 0.05
# Parte del lado de una celda que un muro debe cubrir para cerrarla.
WALL_COVERAGE = 0.7
# Un nombre de recinto es corto; una frase larga es una nota al pie aunque empiece con "Sala".
MAX_ROOM_NAME = 40
# Una polilínea que ocupa casi todo el dibujo es el marco de la lámina, no un recinto.
MAX_OUTLINE_SHARE = 0.25
GRID_LAYER = re.compile(r"EJE", re.IGNORECASE)
WALL_LAYER = re.compile(r"MURO", re.IGNORECASE)
ROOM_TEXT = re.compile(
    r"^(DEPTO|DPTO|DEPARTAMENTO|PASILLO|N[UÚ]CLEO|HALL|BODEGA|SALA|LOCAL|RECINTO|ESCALERA|ASCENSOR|[EB]\d{2,3}\b)",
    re.IGNORECASE,
)
# En una capa de especialidad se omite lo que ya está en la planta: arquitectura (capas "A-", norma AIA)
# y el marco con el rótulo de la lámina.
BASE_LAYER = re.compile(r"^A-|MARCO|ROTULO|R[ÓO]TULO", re.IGNORECASE)
TEXT_TYPES = {"TEXT", "MTEXT", "ATTRIB"}
SKIPPED_TYPES = {"HATCH", "DIMENSION", "VIEWPORT", "IMAGE", "WIPEOUT"}
LINE_COLOR = (40, 46, 56)
GRID_COLOR = (170, 176, 186)
TEXT_COLOR = (20, 24, 32)
# Fuentes con tildes y eñes: DejaVu en el contenedor (fonts-dejavu-core) y Arial en macOS.
FONT_FILES = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
)
# Anclas de Pillow según la alineación del texto en el DXF.
TEXT_H_ANCHORS = {0: "l", 1: "m", 2: "r", 3: "l", 4: "m", 5: "l"}
TEXT_V_ANCHORS = {0: "s", 1: "d", 2: "m", 3: "a"}
MTEXT_ANCHORS = {1: "la", 2: "ma", 3: "ra", 4: "lm", 5: "mm", 6: "rm", 7: "ld", 8: "md", 9: "rd"}

Frame = tuple[float, float, float, float]


class _Transform:
    """Del sistema del dibujo (y hacia arriba) a píxeles de la imagen (y hacia abajo)."""

    def __init__(self, frame: Frame, max_side: int):
        min_x, min_y, max_x, max_y = frame
        span = max(max_x - min_x, max_y - min_y) or 1.0
        self.scale = (max_side - 2 * MARGIN_PX) / span
        self.min_x = min_x
        self.max_y = max_y
        self.width = math.ceil((max_x - min_x) * self.scale) + 2 * MARGIN_PX
        self.height = math.ceil((max_y - min_y) * self.scale) + 2 * MARGIN_PX

    def point(self, x: float, y: float) -> tuple[float, float]:
        return (MARGIN_PX + (x - self.min_x) * self.scale, MARGIN_PX + (self.max_y - y) * self.scale)

    def percent_rect(self, min_x: float, min_y: float, max_x: float, max_y: float) -> dict:
        left, top = self.point(min_x, max_y)
        right, bottom = self.point(max_x, min_y)
        return {
            "left": round(left / self.width * 100, 3),
            "top": round(top / self.height * 100, 3),
            "width": round((right - left) / self.width * 100, 3),
            "height": round((bottom - top) / self.height * 100, 3),
        }


def _read(data: bytes):
    if data.startswith(b"AutoCAD Binary DXF"):
        raise ValueError("El DXF es binario: expórtalo como DXF de texto (ASCII).")
    document, _auditor = recover_read(io.BytesIO(data))
    return document


def _entities(entities) -> Iterator:
    """Entidades del espacio modelo, con los bloques insertados ya desarmados."""
    for entity in entities:
        if entity.dxftype() == "INSERT":
            try:
                yield from _entities(entity.virtual_entities())
            except Exception:  # noqa: BLE001 - un bloque roto no debe impedir dibujar el resto
                continue
        else:
            yield entity


def _text_of(entity) -> str:
    if entity.dxftype() == "MTEXT":
        return entity.plain_text().strip()
    return (entity.dxf.get("text") or "").strip()


def _text_height(entity) -> float:
    attribute = "char_height" if entity.dxftype() == "MTEXT" else "height"
    return entity.dxf.get(attribute) or 0.25


def _text_position(entity) -> tuple[float, float]:
    insert = entity.dxf.get("insert")
    if entity.dxftype() != "MTEXT":
        aligned = entity.dxf.get("halign", 0) or entity.dxf.get("valign", 0)
        if aligned and entity.dxf.hasattr("align_point"):
            insert = entity.dxf.align_point
    return (insert.x, insert.y) if insert is not None else (0.0, 0.0)


def _text_anchor(entity) -> str:
    if entity.dxftype() == "MTEXT":
        return MTEXT_ANCHORS.get(entity.dxf.get("attachment_point", 1), "la")
    return TEXT_H_ANCHORS.get(entity.dxf.get("halign", 0), "l") + TEXT_V_ANCHORS.get(entity.dxf.get("valign", 0), "s")


def _font(size_px: float):
    size = max(MIN_FONT_PX, round(size_px))
    for font_file in FONT_FILES:
        if Path(font_file).exists():
            return ImageFont.truetype(font_file, size)
    return ImageFont.load_default(size=size)


def _merge(values: list[float], tolerance: float) -> list[float]:
    merged: list[float] = []
    for value in sorted(values):
        if not merged or value - merged[-1] > tolerance:
            merged.append(value)
    return merged


def _segments(entity) -> list[tuple[float, float, float, float]]:
    if entity.dxftype() == "LINE":
        start, end = entity.dxf.start, entity.dxf.end
        return [(start.x, start.y, end.x, end.y)]
    if entity.dxftype() == "LWPOLYLINE":
        points = [(point[0], point[1]) for point in entity.get_points()]
        if entity.closed and points:
            points.append(points[0])
        return [(*first, *second) for first, second in zip(points, points[1:], strict=False)]
    return []


class _Walls:
    """Tramos verticales y horizontales de muros, para saber si un lado de una celda está cerrado."""

    def __init__(self, entities: list, tolerance: float):
        self.vertical: list[tuple[float, float, float]] = []
        self.horizontal: list[tuple[float, float, float]] = []
        self.tolerance = tolerance
        for entity in entities:
            if not WALL_LAYER.search(entity.dxf.layer or ""):
                continue
            for x1, y1, x2, y2 in _segments(entity):
                if abs(x1 - x2) <= tolerance:
                    self.vertical.append(((x1 + x2) / 2, min(y1, y2), max(y1, y2)))
                elif abs(y1 - y2) <= tolerance:
                    self.horizontal.append(((y1 + y2) / 2, min(x1, x2), max(x1, x2)))

    @property
    def exist(self) -> bool:
        return bool(self.vertical or self.horizontal)

    def _closes(self, segments, position: float, start: float, end: float) -> bool:
        covered: list[tuple[float, float]] = []
        for at, low, high in segments:
            if abs(at - position) <= self.tolerance * 3 and high > start and low < end:
                covered.append((max(low, start), min(high, end)))
        total, reach = 0.0, start
        for low, high in sorted(covered):
            if high > reach:
                total += high - max(low, reach)
                reach = high
        return total >= (end - start) * WALL_COVERAGE

    def closes_x(self, x: float, y0: float, y1: float) -> bool:
        return self._closes(self.vertical, x, y0, y1)

    def closes_y(self, y: float, x0: float, x1: float) -> bool:
        return self._closes(self.horizontal, y, x0, x1)


def _grid(entities: list, tolerance: float) -> tuple[list[float], list[float]]:
    xs: list[float] = []
    ys: list[float] = []
    for entity in entities:
        if entity.dxftype() != "LINE" or not GRID_LAYER.search(entity.dxf.layer or ""):
            continue
        start, end = entity.dxf.start, entity.dxf.end
        if abs(start.x - end.x) <= tolerance:
            xs.append((start.x + end.x) / 2)
        elif abs(start.y - end.y) <= tolerance:
            ys.append((start.y + end.y) / 2)
    return _merge(xs, tolerance), _merge(ys, tolerance)


def _grid_cell(x: float, y: float, xs: list[float], ys: list[float], walls: _Walls) -> Frame | None:
    """Celda de la grilla que contiene el punto, extendida por los lados que no cierra un muro."""
    column = next((index for index in range(len(xs) - 1) if xs[index] <= x < xs[index + 1]), None)
    row = next((index for index in range(len(ys) - 1) if ys[index] <= y < ys[index + 1]), None)
    if column is None or row is None:
        return None

    left, right, bottom, top = column, column + 1, row, row + 1
    if walls.exist:
        changed = True
        while changed:
            changed = False
            if left > 0 and not walls.closes_x(xs[left], ys[bottom], ys[top]):
                left, changed = left - 1, True
            if right < len(xs) - 1 and not walls.closes_x(xs[right], ys[bottom], ys[top]):
                right, changed = right + 1, True
            if bottom > 0 and not walls.closes_y(ys[bottom], xs[left], xs[right]):
                bottom, changed = bottom - 1, True
            if top < len(ys) - 1 and not walls.closes_y(ys[top], xs[left], xs[right]):
                top, changed = top + 1, True
    return (xs[left], ys[bottom], xs[right], ys[top])


def _closed_outlines(entities: list, drawing_area: float) -> list[Frame]:
    outlines = []
    for entity in entities:
        if entity.dxftype() != "LWPOLYLINE" or not entity.closed or WALL_LAYER.search(entity.dxf.layer or ""):
            continue
        points = [(point[0], point[1]) for point in entity.get_points()]
        if len(points) >= 3:
            xs, ys = [point[0] for point in points], [point[1] for point in points]
            box = (min(xs), min(ys), max(xs), max(ys))
            if (box[2] - box[0]) * (box[3] - box[1]) <= drawing_area * MAX_OUTLINE_SHARE:
                outlines.append(box)
    return sorted(outlines, key=lambda box: (box[2] - box[0]) * (box[3] - box[1]))


def _room_name(text: str) -> str:
    first_line = text.splitlines()[0]
    return re.split(r"\s+[·|–-]\s+", first_line)[0].strip()[:100]


def _propose_zones(entities: list, transform: _Transform, tolerance: float, drawing_area: float) -> list[dict]:
    xs, ys = _grid(entities, tolerance)
    has_grid = len(xs) >= 2 and len(ys) >= 2
    walls = _Walls(entities, tolerance)
    outlines = _closed_outlines(entities, drawing_area)
    proposals: dict[str, dict] = {}
    for entity in entities:
        if entity.dxftype() not in TEXT_TYPES:
            continue
        text = _text_of(entity)
        if not text or not ROOM_TEXT.match(text):
            continue
        name = _room_name(text)
        if name in proposals or len(name) > MAX_ROOM_NAME:
            continue
        x, y = _text_position(entity)
        box = _grid_cell(x, y, xs, ys, walls) if has_grid else None
        if box is None:
            box = next((outline for outline in outlines if outline[0] <= x <= outline[2] and outline[1] <= y <= outline[3]), None)
        if box is not None:
            proposals[name] = {"name": name, "floorPlan": transform.percent_rect(*box)}
    return list(proposals.values())


def render_dxf(
    data: bytes,
    max_side: int = MAX_SIDE_PX,
    frame: Frame | None = None,
    line_color: tuple[int, int, int] | None = None,
) -> RenderedSheet:
    """Dibuja el DXF. Con frame usa ese encuadre (el de la lámina), para que una capa calce sobre ella.

    Falla con ValueError si el DXF no se puede leer o no tiene nada que dibujar.
    """
    try:
        document = _read(data)
    except ezdxf.DXFError as error:
        raise ValueError(f"No se pudo leer el DXF: {error}") from error

    entities = [entity for entity in _entities(document.modelspace()) if entity.dxftype() not in SKIPPED_TYPES]
    if frame:
        own = [entity for entity in entities if not BASE_LAYER.search(entity.dxf.layer or "")]
        entities = own or entities
    extents = bbox.extents(entities, fast=True)
    if not extents.has_data:
        raise ValueError("El DXF no tiene nada dibujado en el espacio modelo.")

    drawing_frame = frame or (extents.extmin.x, extents.extmin.y, extents.extmax.x, extents.extmax.y)
    transform = _Transform(drawing_frame, max_side)
    image = Image.new("RGB", (transform.width, transform.height), "white")
    draw = ImageDraw.Draw(image)
    tolerance = max(extents.size.x, extents.size.y) / 1_000

    for entity in entities:
        if entity.dxftype() in TEXT_TYPES:
            text = _text_of(entity)
            if text:
                size = _text_height(entity) * transform.scale
                anchor = _text_anchor(entity)
                x, y = transform.point(*_text_position(entity))
                lines = text.splitlines()
                if len(lines) == 1:
                    draw.text((x, y), text, fill=line_color or TEXT_COLOR, font=_font(size), anchor=anchor)
                else:
                    draw.multiline_text((x, y), text, fill=line_color or TEXT_COLOR, font=_font(size), anchor=anchor[0] + "a")
            continue
        try:
            entity_path = path.make_path(entity)
        except (TypeError, ValueError):
            continue
        is_grid = GRID_LAYER.search(entity.dxf.layer or "")
        color = GRID_COLOR if is_grid else line_color or LINE_COLOR
        for sub_path in entity_path.sub_paths():
            points = [transform.point(vertex.x, vertex.y) for vertex in sub_path.flattening(FLATTEN_DISTANCE)]
            if len(points) >= 2:
                draw.line(points, fill=color, width=1 if is_grid else 2 if line_color else 1)

    buffer = io.BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    return RenderedSheet(
        png=buffer.getvalue(),
        width=transform.width,
        height=transform.height,
        proposed_zones=[] if frame else _propose_zones(entities, transform, tolerance, extents.size.x * extents.size.y),
        frame=list(drawing_frame),
    )
