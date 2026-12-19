import re
import unicodedata

from src.shared.constants.file_constants import MAX_FILENAME_LENGTH

_UNSAFE = re.compile(r"[^\w.\- ]+", re.UNICODE)


def sanitize_filename(filename: str | None, fallback: str = "archivo") -> str:
    name = unicodedata.normalize("NFC", (filename or "").replace("\\", "/").split("/")[-1])
    name = _UNSAFE.sub("_", name).strip(" .")
    return (name or fallback)[:MAX_FILENAME_LENGTH]
