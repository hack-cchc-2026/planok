import re

_NUMBER = re.compile(r"-?\d[\d.,]*")


def _looks_like_thousands(text: str, separator: str) -> bool:
    """"1.234" o "12,500,000" son miles; "0,125" o "3.5" son decimales."""
    groups = text.lstrip("-").split(separator)
    if len(groups) > 2:
        return all(len(group) == 3 for group in groups[1:])
    whole, decimals = groups
    return len(decimals) == 3 and whole not in ("", "0")


def parse_number(value: object) -> float | None:
    """Número de una celda: acepta números y textos como "1.234,5", "1,234.5", "13 %" o "$ 2.500"."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, int | float):
        return float(value)

    match = _NUMBER.search(str(value))
    if match is None:
        return None
    text = match.group(0).rstrip(".,")

    if "," in text and "." in text:
        # El separador que aparece al final es el decimal.
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")
        else:
            text = text.replace(",", "")
    elif "," in text:
        text = text.replace(",", "") if _looks_like_thousands(text, ",") else text.replace(",", ".")
    elif "." in text and _looks_like_thousands(text, "."):
        text = text.replace(".", "")

    try:
        return float(text)
    except ValueError:
        return None
