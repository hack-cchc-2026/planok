"""DXF reducidos del Edificio Mirador Los Aromos, armados en memoria con las mismas capas y textos.

ELE-01, SAN-01 y EST-01 son capas de la planta tipo ARQ-01 (pisos 2 a 14): repiten la arquitectura (capas "A-")
y agregan lo suyo. ELE-02 es el unilineal y ARQ-03 el corte, documentos de referencia.
"""

import io
from datetime import datetime

import ezdxf
from openpyxl import Workbook

from src.shared.helpers.imports.tests.workbook_support import to_bytes


def _write(document) -> bytes:
    stream = io.StringIO()
    document.write(stream)
    return stream.getvalue().encode("utf-8")


def _base(title: str):
    document = ezdxf.new()
    modelspace = document.modelspace()
    modelspace.add_lwpolyline([(0, 0), (40, 0), (40, 20), (0, 20)], close=True, dxfattribs={"layer": "A-TABIQUE"})
    modelspace.add_text("PASILLO COMÚN", height=0.4, dxfattribs={"layer": "A-TEXTO", "insert": (18, 10)})
    modelspace.add_text("LÁMINA", height=0.3, dxfattribs={"layer": "A-MARCO", "insert": (50, 2)})
    modelspace.add_text(title, height=0.3, dxfattribs={"layer": "A-MARCO", "insert": (50, 1)})
    return document, modelspace


def build_electrical() -> bytes:
    """8 tableros TD-01 a TD-08, 12 centros de alumbrado, 10 enchufes y canalización."""
    document, modelspace = _base("Planta tipo alumbrado y enchufes")
    for index in range(8):
        x = 2 + index * 4.5
        modelspace.add_lwpolyline([(x, 1), (x + 0.6, 1), (x + 0.6, 1.4), (x, 1.4)], close=True, dxfattribs={"layer": "EL-TABL"})
        modelspace.add_text(f"TD-0{index + 1}", height=0.2, dxfattribs={"layer": "EL-TEXTO", "insert": (x, 1.6)})
    for index in range(12):
        modelspace.add_circle((2 + index * 3, 8), 0.2, dxfattribs={"layer": "EL-ALUMB"})
    for index in range(10):
        modelspace.add_circle((2 + index * 3, 14), 0.15, dxfattribs={"layer": "EL-ENCH"})
    modelspace.add_line((1, 1), (39, 1), dxfattribs={"layer": "EL-CIRC"})
    modelspace.add_text("TD-xx: tablero de distribución (ver ELE-02)", height=0.2, dxfattribs={"layer": "EL-TEXTO", "insert": (1, -2)})
    return _write(document)


def build_plumbing() -> bytes:
    """Agua fría y caliente, alcantarillado, 2 WC, 2 LAV, 1 LP y 2 shafts con medidor."""
    document, modelspace = _base("Planta tipo instalaciones sanitarias")
    for layer in ("S-AP-FRIA", "S-AP-CAL", "S-ALC"):
        modelspace.add_lwpolyline([(1, 2), (10, 2), (10, 6)], dxfattribs={"layer": layer})
    for index, name in enumerate(["WC", "LAV", "WC", "LAV", "LP"]):
        modelspace.add_circle((3 + index * 2, 5), 0.2, dxfattribs={"layer": "S-ARTEF"})
        modelspace.add_text(name, height=0.2, dxfattribs={"layer": "S-ARTEF", "insert": (3 + index * 2, 5.4)})
    for x in (5, 25):
        modelspace.add_text("SH", height=0.3, dxfattribs={"layer": "S-TEXTO", "insert": (x, 10)})
    modelspace.add_text("SH: shaft sanitario con medidor de agua remarcador", height=0.2, dxfattribs={"layer": "S-TEXTO", "insert": (1, -2)})
    return _write(document)


def build_structure() -> bytes:
    """Muros M-1 a M-4 con espesores, losas L-1 a L-3 de 15 cm y notas de hormigón y acero."""
    document, modelspace = _base("Planta de estructura tipo")
    for index in range(4):
        modelspace.add_lwpolyline([(index * 10, 0), (index * 10 + 0.2, 0), (index * 10 + 0.2, 20), (index * 10, 20)], close=True, dxfattribs={"layer": "E-MURO"})
    for text in ("M-1 e=20", "M-2 e=20", "M-3 e=20", "M-4 e=25"):
        modelspace.add_text(text, height=0.2, dxfattribs={"layer": "E-TEXTO", "insert": (1, 1)})
    for index in range(1, 4):
        modelspace.add_line((index * 10, 0), (index * 10, 20), dxfattribs={"layer": "E-LOSA"})
        modelspace.add_text(f"L-{index} e=15 cm", height=0.2, dxfattribs={"layer": "E-LOSA", "insert": (index * 10 - 5, 10)})
    modelspace.add_text("1. Hormigón muros y losas: H30 (NCh170).", height=0.2, dxfattribs={"layer": "E-TEXTO", "insert": (1, -2)})
    modelspace.add_text("2. Acero de refuerzo: A630-420H (NCh204).", height=0.2, dxfattribs={"layer": "E-TEXTO", "insert": (1, -3)})
    return _write(document)


def build_single_line() -> bytes:
    """Unilineal del tablero tipo: circuitos C1 a C3 con diferencial de 30 mA."""
    document, modelspace = _base("Diagrama unilineal y cuadro de cargas")
    modelspace.add_text("DIAGRAMA UNILINEAL TABLERO DE DEPARTAMENTO TIPO (TD-xx)", height=0.3, dxfattribs={"layer": "A-TEXTO", "insert": (1, 19)})
    for index in range(1, 4):
        modelspace.add_line((index * 5, 2), (index * 5, 12), dxfattribs={"layer": "EL-CIRC"})
        modelspace.add_text(f"C{index}", height=0.3, dxfattribs={"layer": "EL-TEXTO", "insert": (index * 5, 13)})
        modelspace.add_text("MCB 1x16 A + DR 25 A/30 mA", height=0.2, dxfattribs={"layer": "EL-TEXTO", "insert": (index * 5, 14)})
    return _write(document)


def build_section() -> bytes:
    """Corte con los niveles de piso terminado de los pisos 1 a 3."""
    document, modelspace = _base("Corte esquemático")
    for level, npt in ((1, "+0,00"), (2, "+2,55"), (3, "+5,10")):
        modelspace.add_line((0, level * 2.55), (40, level * 2.55), dxfattribs={"layer": "A-COTAS"})
        modelspace.add_text(f"PISO {level}   NPT {npt}", height=0.3, dxfattribs={"layer": "A-TEXTO", "insert": (41, level * 2.55)})
    return _write(document)


FLOOR_ACTIVITIES = (
    "Obra gruesa piso {level} (muros + losa)",
    "Instalaciones embutidas (sanitarias, eléctricas, gas) piso {level}",
    "Ventanas, puertas, muebles y artefactos piso {level}",
    "Pisos, quincallería y aseo piso {level}",
)


def build_floor_gantt() -> bytes:
    """Gantt con cuatro actividades por piso en los pisos 2 y 3, más una global sin piso."""
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Programa"
    sheet.append(["Fecha de corte", datetime(2027, 12, 15)])
    sheet.append(["ID", "EDT", "Actividad", "Duración", "Predecesoras", "Inicio", "Fin", "% Plan corte", "% Real corte"])
    sheet.append([1, "1", "Obras preliminares", 10, None, datetime(2027, 1, 4), datetime(2027, 1, 14), 1, 1])
    sheet.append([2, "1.1", "Instalación de faena", 10, None, datetime(2027, 1, 4), datetime(2027, 1, 14), 1, 1])
    row = 3
    for chapter, level in ((2, 2), (3, 3)):
        sheet.append([row, str(chapter), f"Piso {level}", 40, None, datetime(2027, 2, 1), datetime(2027, 3, 13), 0, 0])
        row += 1
        for index, activity in enumerate(FLOOR_ACTIVITIES, start=1):
            start = datetime(2027, 2, 1 + index * 5)
            sheet.append([row, f"{chapter}.{index}", activity.format(level=level), 5, None, start, datetime(2027, 2, 6 + index * 5), 0, 0])
            row += 1
    return to_bytes(workbook)
