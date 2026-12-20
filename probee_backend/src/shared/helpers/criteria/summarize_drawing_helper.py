"""Resumen por capa de un DXF: cuántos elementos de cada tipo tiene y qué textos trae.

Es la base de los criterios propuestos por reglas: los símbolos de una capa (bloques, círculos o polilíneas
cerradas) se cuentan, y los textos dan los códigos del plano (TD-01, M-1, L-3, C1, "PISO 5 NPT +10,20").
"""

import io
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass, field

import ezdxf
from ezdxf.recover import read as recover_read

TEXT_TYPES = {"TEXT", "MTEXT", "ATTRIB"}


@dataclass
class LayerSummary:
    name: str
    counts: Counter = field(default_factory=Counter)
    texts: list[str] = field(default_factory=list)

    @property
    def symbols(self) -> int:
        """Símbolos de la capa: bloques insertados; si no hay, círculos; si no, polilíneas cerradas."""
        for kind in ("INSERT", "CIRCLE", "CLOSED"):
            if self.counts[kind]:
                return self.counts[kind]
        return 0

    def text_counts(self) -> Counter:
        return Counter(self.texts)


@dataclass
class DrawingSummary:
    layers: dict[str, LayerSummary] = field(default_factory=dict)

    def layer(self, name: str) -> LayerSummary:
        return self.layers.setdefault(name, LayerSummary(name))

    def texts(self) -> list[str]:
        return [text for layer in self.layers.values() for text in layer.texts]


def _text_of(entity) -> str:
    if entity.dxftype() == "MTEXT":
        return entity.plain_text().strip()
    return (entity.dxf.get("text") or "").strip()


def _attributes(insert) -> Iterator:
    try:
        yield from insert.attribs
    except AttributeError:
        return


def summarize_drawing(data: bytes) -> DrawingSummary:
    """Resume el espacio modelo del DXF por capa. Falla con ValueError si no se puede leer."""
    if data.startswith(b"AutoCAD Binary DXF"):
        raise ValueError("el DXF es binario; expórtalo como DXF de texto (ASCII)")
    try:
        document, _auditor = recover_read(io.BytesIO(data))
    except ezdxf.DXFError as error:
        raise ValueError(str(error)) from error

    summary = DrawingSummary()
    for entity in document.modelspace():
        kind = entity.dxftype()
        layer = summary.layer(entity.dxf.get("layer") or "0")
        layer.counts[kind] += 1
        if kind == "LWPOLYLINE" and entity.closed:
            layer.counts["CLOSED"] += 1
        if kind in TEXT_TYPES:
            text = _text_of(entity)
            if text:
                layer.texts.append(text)
        if kind == "INSERT":
            for attribute in _attributes(entity):
                text = _text_of(attribute)
                if text:
                    summary.layer(attribute.dxf.get("layer") or layer.name).texts.append(text)
    return summary
