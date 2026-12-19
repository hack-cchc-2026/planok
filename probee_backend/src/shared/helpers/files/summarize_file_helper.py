import io
import re

from PIL import Image

from src.shared.constants.file_constants import MEDIA_KINDS, VIDEO_KINDS
from src.shared.enums.file_kind_enum import FileKind
from src.shared.helpers.files.extract_media_metadata_helper import extract_media_metadata

DWG_VERSIONS = {
    "AC1009": "AutoCAD R11/R12",
    "AC1012": "AutoCAD R13",
    "AC1014": "AutoCAD R14",
    "AC1015": "AutoCAD 2000",
    "AC1018": "AutoCAD 2004",
    "AC1021": "AutoCAD 2007",
    "AC1024": "AutoCAD 2010",
    "AC1027": "AutoCAD 2013",
    "AC1032": "AutoCAD 2018 o posterior",
}
MAX_LAYERS = 60
_PDF_PAGE = re.compile(rb"/Type\s*/Page(?![s\w])")


def _summarize_dxf(data: bytes) -> dict:
    if data.startswith(b"AutoCAD Binary DXF"):
        return {"format": "DXF binario"}

    lines = data.decode("latin-1").splitlines()
    pairs = [(lines[i].strip(), lines[i + 1].strip()) for i in range(0, len(lines) - 1, 2)]
    layers: list[str] = []
    entity_counts: dict[str, int] = {}
    version = None
    section = None
    in_layer_table = False
    previous_value = None

    for code, value in pairs:
        if code == "0" and value in ("SECTION", "ENDSEC"):
            section = None
        elif code == "2" and previous_value == "SECTION":
            section = value
        elif section == "HEADER" and code == "9" and value == "$ACADVER":
            version = "pending"
        elif version == "pending" and code == "1":
            version = value
        elif section == "TABLES" and code == "0":
            in_layer_table = value == "LAYER"
        elif section == "TABLES" and in_layer_table and code == "2" and len(layers) < MAX_LAYERS:
            layers.append(value)
        elif section == "ENTITIES" and code == "0" and value not in ("ENDSEC", "SEQEND"):
            entity_counts[value] = entity_counts.get(value, 0) + 1
        previous_value = value

    return {
        "format": "DXF",
        "version": DWG_VERSIONS.get(version or "", version),
        "layers": layers,
        "entityCounts": dict(sorted(entity_counts.items(), key=lambda item: -item[1])),
    }


def summarize_file(kind: FileKind, data: bytes) -> dict:
    """Datos que se pueden leer sin herramientas de CAD. Sirven al asistente y al listado de documentos."""
    if kind == FileKind.DXF:
        return _summarize_dxf(data)
    if kind == FileKind.DWG:
        code = data[:6].decode("ascii", errors="replace")
        return {
            "format": "DWG",
            "version": DWG_VERSIONS.get(code, code),
            "note": "DWG es binario: se guarda y se descarga, pero su contenido no se lee aquí. Exporta a DXF o PDF para revisarlo.",
        }
    if kind == FileKind.PDF:
        return {"format": "PDF", "pages": len(_PDF_PAGE.findall(data)) or None}
    if kind == FileKind.XLSX:
        return {"format": "XLSX", "sizeBytes": len(data)}
    # "metadata" trae la ubicación GPS y la fecha de captura si el archivo las incluye.
    metadata = extract_media_metadata(kind, data)
    if kind in MEDIA_KINDS:
        return {
            "format": kind.value.upper(),
            "mediaType": "video" if kind in VIDEO_KINDS else "audio",
            "sizeBytes": len(data),
            "metadata": metadata,
        }
    try:
        with Image.open(io.BytesIO(data)) as image:
            return {"format": kind.value.upper(), "width": image.width, "height": image.height, "metadata": metadata}
    except Exception:
        return {"format": kind.value.upper(), "metadata": metadata}
