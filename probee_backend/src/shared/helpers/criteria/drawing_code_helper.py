import re
from pathlib import Path

_CODE = re.compile(r"^([A-Za-z]{2,4})[-_ ]?(\d{1,3})(?=$|[-_ .])")


def drawing_code(filename: str | None, fallback: str) -> str:
    """Código del plano según el nombre del archivo ("ELE-01_Planta_Electrica.dxf" → "ELE-01")."""
    match = _CODE.match(Path(filename or "").stem)
    if match is None:
        return fallback
    return f"{match.group(1).upper()}-{match.group(2).zfill(2)}"
