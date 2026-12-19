import io
import zipfile

from src.shared.enums.file_kind_enum import FileKind

DXF_PROBE_BYTES = 4096


def _looks_like_ascii_dxf(data: bytes) -> bool:
    head = data[:DXF_PROBE_BYTES]
    try:
        text = head.decode("ascii")
    except UnicodeDecodeError:
        return False
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return len(lines) >= 2 and lines[0] == "0" and lines[1] == "SECTION"


def _detect_media_kind(data: bytes) -> FileKind | None:
    if len(data) >= 12 and data[4:8] == b"ftyp":
        brand = data[8:12]
        if brand == b"qt  ":
            return FileKind.MOV
        if brand in (b"M4A ", b"M4B ", b"M4P "):
            return FileKind.M4A
        return FileKind.MP4
    if data.startswith(b"\x1a\x45\xdf\xa3") and b"webm" in data[:64]:
        return FileKind.WEBM
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WAVE":
        return FileKind.WAV
    if data.startswith(b"OggS"):
        return FileKind.OGG
    # MP3: etiqueta ID3 o sincronía de cuadro MPEG (11 bits en 1).
    if data.startswith(b"ID3") or (len(data) >= 2 and data[0] == 0xFF and data[1] & 0xE0 == 0xE0):
        return FileKind.MP3
    return None


def _is_xlsx(data: bytes) -> bool:
    """Un XLSX es un ZIP con xl/workbook.xml adentro (un DOCX o un ZIP cualquiera no lo es)."""
    if not data.startswith(b"PK\x03\x04"):
        return False
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            return "xl/workbook.xml" in archive.namelist()
    except zipfile.BadZipFile:
        return False


def detect_file_kind(data: bytes) -> FileKind | None:
    """Reconoce el tipo por su contenido (firma), sin confiar en el nombre ni en el tipo declarado."""
    if data.startswith(b"\xff\xd8\xff"):
        return FileKind.JPEG
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return FileKind.PNG
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return FileKind.WEBP
    if data.startswith((b"GIF87a", b"GIF89a")):
        return FileKind.GIF
    if data.startswith(b"%PDF-"):
        return FileKind.PDF
    if _is_xlsx(data):
        return FileKind.XLSX
    if data[:4] == b"AC10" and data[4:6].isdigit():
        return FileKind.DWG
    if data.startswith(b"AutoCAD Binary DXF") or _looks_like_ascii_dxf(data):
        return FileKind.DXF
    return _detect_media_kind(data)
