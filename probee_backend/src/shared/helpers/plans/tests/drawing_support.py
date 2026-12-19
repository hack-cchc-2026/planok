"""Archivos de prueba hechos en memoria: un DXF con grilla de ejes y departamentos, un PDF y una imagen."""

import io

import ezdxf
from PIL import Image


def build_dxf() -> bytes:
    """Planta de 30 × 10 con ejes 1 a 4 (cada 10) y A a B, muros en cada eje; dos departamentos y un pasillo."""
    document = ezdxf.new()
    modelspace = document.modelspace()
    for name in ("A-EJES", "A-TEXTO", "A-MUROS"):
        document.layers.add(name)
    for x in (0, 10, 20, 30):
        modelspace.add_line((x, -1), (x, 11), dxfattribs={"layer": "A-EJES"})
    for y in (0, 10):
        modelspace.add_line((-1, y), (31, y), dxfattribs={"layer": "A-EJES"})
    modelspace.add_lwpolyline([(0, 0), (30, 0), (30, 10), (0, 10)], close=True, dxfattribs={"layer": "A-MUROS"})
    modelspace.add_circle((15, 5), 1, dxfattribs={"layer": "A-MUROS"})
    for x in (10, 20):
        modelspace.add_line((x, 0), (x, 10), dxfattribs={"layer": "A-MUROS"})
    modelspace.add_text("DEPTO X01 · 3D2B · 76,0 m²", height=0.5, dxfattribs={"layer": "A-TEXTO", "insert": (2, 5)})
    modelspace.add_mtext("PASILLO", dxfattribs={"layer": "A-TEXTO", "insert": (12, 5), "char_height": 0.5})
    modelspace.add_text("DEPTO X02", height=0.5, dxfattribs={"layer": "A-TEXTO", "insert": (22, 5)})
    modelspace.add_text("Planta tipo pisos 2 al 14", height=0.5, dxfattribs={"layer": "A-TEXTO", "insert": (0, 12)})
    stream = io.StringIO()
    document.write(stream)
    return stream.getvalue().encode("utf-8")


def build_unit_plan() -> bytes:
    """Dos departamentos en una grilla de 3 × 1 celdas: el primero cruza el eje 2 sin muro y ocupa dos celdas.

    Abajo una nota larga que empieza con "Sala" y no es recinto; a la derecha estacionamientos sin grilla.
    """
    document = ezdxf.new()
    modelspace = document.modelspace()
    for x in (0, 10, 20, 30):
        modelspace.add_line((x, -1), (x, 11), dxfattribs={"layer": "A-EJES"})
    for y in (0, 10):
        modelspace.add_line((-1, y), (31, y), dxfattribs={"layer": "A-EJES"})
    for x in (0, 20, 30):
        modelspace.add_lwpolyline([(x - 0.1, 0), (x + 0.1, 0), (x + 0.1, 10), (x - 0.1, 10)], close=True, dxfattribs={"layer": "A-MURO-HA"})
    for y in (0, 10):
        modelspace.add_lwpolyline([(0, y - 0.1), (30, y - 0.1), (30, y + 0.1), (0, y + 0.1)], close=True, dxfattribs={"layer": "A-MURO-HA"})
    modelspace.add_text("DEPTO X01 · 2D2B", height=0.5, dxfattribs={"layer": "A-TEXTO", "insert": (2, 5)})
    modelspace.add_text("DEPTO X02", height=0.5, dxfattribs={"layer": "A-TEXTO", "insert": (22, 5)})
    modelspace.add_text("Sala de bombas y estanques en el nivel -2, bajo la rampa (ver especialidades)", height=0.5, dxfattribs={"layer": "A-TEXTO", "insert": (2, -3)})
    for index in range(2):
        x = 40 + index * 3
        modelspace.add_lwpolyline([(x, 0), (x + 2.5, 0), (x + 2.5, 5), (x, 5)], close=True, dxfattribs={"layer": "A-ESTAC"})
    stream = io.StringIO()
    document.write(stream)
    return stream.getvalue().encode("utf-8")


def build_specialty_layer() -> bytes:
    """Capa eléctrica dibujada sobre la misma planta: repite los muros (A-) y agrega un tablero."""
    document = ezdxf.new()
    modelspace = document.modelspace()
    modelspace.add_lwpolyline([(0, 0), (30, 0), (30, 10), (0, 10)], close=True, dxfattribs={"layer": "A-MURO-HA"})
    modelspace.add_lwpolyline([(4, 4), (6, 4), (6, 6), (4, 6)], close=True, dxfattribs={"layer": "EL-TABL"})
    stream = io.StringIO()
    document.write(stream)
    return stream.getvalue().encode("utf-8")


def build_pdf(pages: int = 2) -> bytes:
    images = [Image.new("RGB", (842, 595), "white") for _ in range(pages)]
    buffer = io.BytesIO()
    images[0].save(buffer, format="PDF", save_all=True, append_images=images[1:])
    return buffer.getvalue()


def build_jpeg(width: int = 4000, height: int = 3000) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (width, height), "white").save(buffer, format="JPEG")
    return buffer.getvalue()
