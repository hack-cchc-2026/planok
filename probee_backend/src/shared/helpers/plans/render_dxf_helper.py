"""Dibuja un DXF como PNG con Pillow y propone recintos con sus textos y la grilla de ejes.

Sin modelo: el DXF trae las coordenadas exactas. Un texto como "DEPTO X01 · 3D2B · 76,0 m²" cae dentro de una
celda de la grilla de ejes (capa con "EJE" en el nombre); esa celda es el rectángulo del recinto.
"""

import io
import math
import re
from collections.abc import Iterator

import ezdxf
from ezdxf import bbox, path
from ezdxf.recover import read as recover_read
from PIL import Image, ImageDraw, ImageFont

from src.shared.helpers.plans.render_pdf_page_helper import MAX_SIDE_PX
from src.shared.helpers.plans.rendered_sheet import RenderedSheet

MARGIN_PX = 40
MIN_FONT_PX = 9
FLATTEN_DISTANCE = 0.05
GRID_LAYER = re.compile(r"EJE", re.IGNORECASE)
ROOM_TEXT = re.compile(
    r"^(DEPTO|DPTO|DEPARTAMENTO|PASILLO|N[UÚ]CLEO|HALL|BODEGA|SALA|LOCAL|RECINTO|ESCALERA|ASCENSOR|E\d{2,3}\b)",
    re.IGNORECASE,
)
TEXT_TYPES = {"TEXT", "MTEXT", "ATTRIB"}
SKIPPED_TYPES = {"HATCH", "DIMENSION", "VIEWPORT", "IMAGE", "WIPEOUT"}
LINE_COLOR = (40, 46, 56)
GRID_COLOR = (170, 176, 186)
TEXT_COLOR = (20, 24, 32)


class _Transform:
    """Del sistema del dibujo (y hacia arriba) a píxeles de la imagen (y hacia abajo)."""

    def __init__(self, min_x: float, min_y: float, max_x: float, max_y: float, max_side: int):
        span = max(max_x - min_x, max_y - min_y) or 1.0
        self.scale = (max_side - 2 * MARGIN_PX) / span
        self.min_x = min_x
        self.max_y = max_y
        self.width = math.ceil((max_x - min_x) * self.scale) + 2 * MARGIN_PX
        self.height = math.ceil((max_y - min_y) * self.scale) + 2 * MARGIN_PX

    def point(self, x: float, y: float) -> tuple[float, float]:
        return (MARGIN_PX + (x - self.min_x) * self.scale, MARGIN_PX + (self.max_y - y) * self.scale)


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
    if entity.dxftype() == "TEXT" and entity.dxf.get("halign", 0) and entity.dxf.hasattr("align_point"):
        insert = entity.dxf.align_point
    return (insert.x, insert.y) if insert is not None else (0.0, 0.0)


def _merge(values: list[float], tolerance: float) -> list[float]:
    merged: list[float] = []
    for value in sorted(values):
        if not merged or value - merged[-1] > tolerance:
            merged.append(value)
    return merged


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


def _cell(value: float, lines: list[float]) -> tuple[float, float] | None:
    lower = [line for line in lines if line <= value]
    upper = [line for line in lines if line > value]
    return (max(lower), min(upper)) if lower and upper else None


def _room_name(text: str) -> str:
    first_line = text.splitlines()[0]
    return re.split(r"\s+[·|-]\s+", first_line)[0].strip()[:100]


def _propose_zones(entities: list, transform: _Transform, tolerance: float) -> list[dict]:
    xs, ys = _grid(entities, tolerance)
    proposals: dict[str, dict] = {}
    for entity in entities:
        if entity.dxftype() not in TEXT_TYPES:
            continue
        text = _text_of(entity)
        if not text or not ROOM_TEXT.match(text):
            continue
        x, y = _text_position(entity)
        column, row = _cell(x, xs), _cell(y, ys)
        name = _room_name(text)
        if column is None or row is None or name in proposals:
            continue
        left, top = transform.point(column[0], row[1])
        right, bottom = transform.point(column[1], row[0])
        proposals[name] = {
            "name": name,
            "floorPlan": {
                "left": round(left / transform.width * 100, 3),
                "top": round(top / transform.height * 100, 3),
                "width": round((right - left) / transform.width * 100, 3),
                "height": round((bottom - top) / transform.height * 100, 3),
            },
        }
    return list(proposals.values())


def _font(size_px: float):
    return ImageFont.load_default(size=max(MIN_FONT_PX, round(size_px)))


def render_dxf(data: bytes, max_side: int = MAX_SIDE_PX) -> RenderedSheet:
    """Falla con ValueError si el DXF no se puede leer o no tiene nada que dibujar."""
    try:
        document = _read(data)
    except ezdxf.DXFError as error:
        raise ValueError(f"No se pudo leer el DXF: {error}") from error

    modelspace = document.modelspace()
    entities = [entity for entity in _entities(modelspace) if entity.dxftype() not in SKIPPED_TYPES]
    extents = bbox.extents(entities, fast=True)
    if not extents.has_data:
        raise ValueError("El DXF no tiene nada dibujado en el espacio modelo.")

    transform = _Transform(extents.extmin.x, extents.extmin.y, extents.extmax.x, extents.extmax.y, max_side)
    image = Image.new("RGB", (transform.width, transform.height), "white")
    draw = ImageDraw.Draw(image)
    tolerance = max(extents.size.x, extents.size.y) / 10_000

    for entity in entities:
        if entity.dxftype() in TEXT_TYPES:
            text = _text_of(entity)
            if text:
                height = _text_height(entity) * transform.scale
                x, y = transform.point(*_text_position(entity))
                printable = text.replace("²", "2").replace("³", "3")
                draw.multiline_text((x, y - height), printable, fill=TEXT_COLOR, font=_font(height))
            continue
        try:
            entity_path = path.make_path(entity)
        except (TypeError, ValueError):
            continue
        color = GRID_COLOR if GRID_LAYER.search(entity.dxf.layer or "") else LINE_COLOR
        for sub_path in entity_path.sub_paths():
            points = [transform.point(vertex.x, vertex.y) for vertex in sub_path.flattening(FLATTEN_DISTANCE)]
            if len(points) >= 2:
                draw.line(points, fill=color, width=1)

    buffer = io.BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    return RenderedSheet(
        png=buffer.getvalue(),
        width=transform.width,
        height=transform.height,
        proposed_zones=_propose_zones(entities, transform, tolerance),
    )
