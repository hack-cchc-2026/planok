"""Lee la ubicación GPS y la fecha de captura que traen las fotos (EXIF) y los videos o audios (MP4, MOV, M4A).

Son funciones puras: no abren archivos ni usan la red. Los datos de un archivo no son prueba de dónde se tomó
(se pueden editar), por eso solo se usan cuando la persona no entrega la ubicación y las banderas de evidencia
siguen comparándola con la obra.
"""

import io
import re
import struct
from datetime import datetime, timedelta, timezone

from PIL import Image

from src.shared.constants.file_constants import IMAGE_KINDS
from src.shared.enums.file_kind_enum import FileKind

EXIF_GPS_IFD = 0x8825
EXIF_IFD = 0x8769
GPS_LAT_REF, GPS_LAT, GPS_LON_REF, GPS_LON, GPS_ALT_REF, GPS_ALT, GPS_TIME, GPS_DATE = 1, 2, 3, 4, 5, 6, 7, 29
EXIF_DATETIME_ORIGINAL = 36867
EXIF_OFFSET_TIME_ORIGINAL = 36881
EXIF_MAKE = 271
EXIF_MODEL = 272

MP4_KINDS = frozenset({FileKind.MP4, FileKind.MOV, FileKind.M4A})
QUICKTIME_EPOCH = datetime(1904, 1, 1, tzinfo=timezone.utc)
MIN_PLAUSIBLE_DATE = datetime(2000, 1, 1, tzinfo=timezone.utc)
ISO6709 = re.compile(rb"([+-]\d{1,2}(?:\.\d+)?)([+-]\d{1,3}(?:\.\d+)?)(?:([+-]\d+(?:\.\d+)?))?/?")
MAX_BOX_DEPTH = 4


def _valid_position(lat: float | None, lon: float | None) -> bool:
    if lat is None or lon is None or not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return False
    # (0, 0) es el valor que muchas cámaras guardan cuando no tienen señal GPS.
    return not (lat == 0 and lon == 0)


def _plausible(moment: datetime | None, now: datetime) -> datetime | None:
    if moment is None or moment < MIN_PLAUSIBLE_DATE or moment > now + timedelta(minutes=5):
        return None
    return moment


def _to_degrees(value, ref) -> float | None:
    try:
        degrees, minutes, seconds = (float(part) for part in value)
    except (TypeError, ValueError):
        return None
    result = degrees + minutes / 60 + seconds / 3600
    return -result if str(ref).upper() in ("S", "W") else result


def _parse_exif_datetime(text: object, offset: object) -> datetime | None:
    try:
        moment = datetime.strptime(str(text).strip(), "%Y:%m:%d %H:%M:%S")
    except ValueError:
        return None
    match = re.fullmatch(r"([+-])(\d{2}):(\d{2})", str(offset or "").strip())
    if match is None:
        return None
    delta = timedelta(hours=int(match.group(2)), minutes=int(match.group(3)))
    zone = timezone(delta if match.group(1) == "+" else -delta)
    return moment.replace(tzinfo=zone).astimezone(timezone.utc)


def _read_photo(data: bytes, now: datetime) -> dict:
    try:
        with Image.open(io.BytesIO(data)) as image:
            exif = image.getexif()
            gps = exif.get_ifd(EXIF_GPS_IFD)
            exif_ifd = exif.get_ifd(EXIF_IFD)
            make, model = exif.get(EXIF_MAKE), exif.get(EXIF_MODEL)
    except Exception:
        return {}

    metadata: dict = {}
    lat = _to_degrees(gps.get(GPS_LAT), gps.get(GPS_LAT_REF)) if gps.get(GPS_LAT) else None
    lon = _to_degrees(gps.get(GPS_LON), gps.get(GPS_LON_REF)) if gps.get(GPS_LON) else None
    if _valid_position(lat, lon):
        metadata["lat"], metadata["lon"] = round(lat, 7), round(lon, 7)
        try:
            if gps.get(GPS_ALT) is not None:
                altitude = float(gps[GPS_ALT])
                metadata["altitude"] = round(-altitude if gps.get(GPS_ALT_REF) == 1 else altitude, 1)
        except (TypeError, ValueError):
            pass

    captured_at = None
    try:
        hours, minutes, seconds = (float(part) for part in gps[GPS_TIME])
        day = datetime.strptime(str(gps[GPS_DATE]).strip(), "%Y:%m:%d").replace(tzinfo=timezone.utc)
        captured_at = day + timedelta(hours=hours, minutes=minutes, seconds=seconds)
    except (KeyError, TypeError, ValueError):
        pass
    if captured_at is None:
        captured_at = _parse_exif_datetime(
            exif_ifd.get(EXIF_DATETIME_ORIGINAL), exif_ifd.get(EXIF_OFFSET_TIME_ORIGINAL)
        )
    captured_at = _plausible(captured_at, now)
    if captured_at is not None:
        metadata["capturedAt"] = captured_at.isoformat()
    if make or model:
        metadata["device"] = " ".join(str(part).strip() for part in (make, model) if part)[:80]
    return metadata


def _walk_boxes(data: bytes, start: int, end: int):
    position = start
    while position + 8 <= end:
        size, kind = struct.unpack(">I4s", data[position : position + 8])
        header = 8
        if size == 1 and position + 16 <= end:
            size = struct.unpack(">Q", data[position + 8 : position + 16])[0]
            header = 16
        elif size == 0:
            size = end - position
        if size < header or position + size > end:
            return
        yield kind, position + header, position + size
        position += size


def _find_box(data: bytes, start: int, end: int, path: list[bytes]) -> tuple[int, int] | None:
    for kind, body_start, body_end in _walk_boxes(data, start, end):
        if kind == path[0]:
            return (body_start, body_end) if len(path) == 1 else _find_box(data, body_start, body_end, path[1:])
    return None


def _parse_iso6709(raw: bytes) -> tuple[float, float] | None:
    match = ISO6709.search(raw)
    if match is None:
        return None
    lat, lon = float(match.group(1)), float(match.group(2))
    return (lat, lon) if _valid_position(lat, lon) else None


def _read_mp4(data: bytes, now: datetime) -> dict:
    moov = _find_box(data, 0, len(data), [b"moov"])
    if moov is None:
        return {}
    metadata: dict = {}

    # Android y QuickTime guardan la posición en ©xyz; iOS la guarda en la clave com.apple.quicktime.location.ISO6709.
    position = None
    atom = _find_box(data, moov[0], moov[1], [b"udta", b"\xa9xyz"])
    if atom is not None:
        # Los 4 primeros bytes son el largo del texto y el idioma.
        position = _parse_iso6709(data[atom[0] + 4 : atom[1]])
    if position is None:
        marker = data.find(b"com.apple.quicktime.location.ISO6709", moov[0], moov[1])
        if marker != -1:
            position = _parse_iso6709(data[marker + 36 : min(moov[1], marker + 36 + 400)])
    if position is not None:
        metadata["lat"], metadata["lon"] = round(position[0], 7), round(position[1], 7)

    mvhd = _find_box(data, moov[0], moov[1], [b"mvhd"])
    if mvhd is not None and mvhd[1] - mvhd[0] >= 12:
        version = data[mvhd[0]]
        try:
            seconds = (
                struct.unpack(">Q", data[mvhd[0] + 4 : mvhd[0] + 12])[0]
                if version == 1
                else struct.unpack(">I", data[mvhd[0] + 4 : mvhd[0] + 8])[0]
            )
            created = _plausible(QUICKTIME_EPOCH + timedelta(seconds=seconds), now)
        except (struct.error, OverflowError):
            created = None
        if created is not None:
            metadata["capturedAt"] = created.isoformat()
    return metadata


def extract_media_metadata(kind: FileKind, data: bytes, now: datetime | None = None) -> dict:
    """Devuelve {"lat", "lon", "altitude", "capturedAt", "device"} con lo que el archivo traiga; vacío si no hay nada."""
    moment = now or datetime.now(timezone.utc)
    try:
        if kind in IMAGE_KINDS:
            return _read_photo(data, moment)
        if kind in MP4_KINDS:
            return _read_mp4(data, moment)
    except Exception:
        return {}
    return {}
