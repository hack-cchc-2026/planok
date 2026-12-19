import re
import unicodedata

_NON_WORD = re.compile(r"[^a-z0-9%]+")


def normalize_text(value: object) -> str:
    """Texto en minúsculas, sin tildes ni signos, para comparar encabezados y nombres."""
    if value is None:
        return ""
    text = unicodedata.normalize("NFD", str(value)).encode("ascii", "ignore").decode("ascii").lower()
    return _NON_WORD.sub(" ", text).strip()
