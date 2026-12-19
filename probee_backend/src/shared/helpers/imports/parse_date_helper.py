import re
from datetime import date, datetime

_ISO = re.compile(r"(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})")
_CHILEAN = re.compile(r"(\d{1,2})[-/.](\d{1,2})[-/.](\d{2,4})")


def parse_date(value: object) -> date | None:
    """Fecha de una celda: acepta fechas de Excel y textos como "15-12-2027", "15/12/27" o "2027-12-15"."""
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if value is None:
        return None

    text = str(value)
    iso = _ISO.search(text)
    try:
        if iso:
            return date(int(iso.group(1)), int(iso.group(2)), int(iso.group(3)))
        chilean = _CHILEAN.search(text)
        if chilean:
            year = int(chilean.group(3))
            return date(year + 2000 if year < 100 else year, int(chilean.group(2)), int(chilean.group(1)))
    except ValueError:
        return None
    return None
