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
    if data[:4] == b"AC10" and data[4:6].isdigit():
        return FileKind.DWG
    if data.startswith(b"AutoCAD Binary DXF") or _looks_like_ascii_dxf(data):
        return FileKind.DXF
    return None
