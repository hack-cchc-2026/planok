"""Archivos de prueba hechos en memoria: un DXF con grilla de ejes y departamentos, un PDF y una imagen."""

import io

import ezdxf
from PIL import Image


def build_dxf() -> bytes:
    """Planta de 30 × 10 con ejes 1 a 4 (cada 10) y A a B; dos departamentos y un pasillo en sus celdas."""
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
    modelspace.add_text("DEPTO X01 · 3D2B · 76,0 m²", height=0.5, dxfattribs={"layer": "A-TEXTO", "insert": (2, 5)})
    modelspace.add_mtext("PASILLO", dxfattribs={"layer": "A-TEXTO", "insert": (12, 5), "char_height": 0.5})
    modelspace.add_text("DEPTO X02", height=0.5, dxfattribs={"layer": "A-TEXTO", "insert": (22, 5)})
    modelspace.add_text("Planta tipo pisos 2 al 14", height=0.5, dxfattribs={"layer": "A-TEXTO", "insert": (0, 12)})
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
