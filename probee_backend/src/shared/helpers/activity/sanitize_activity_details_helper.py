SENSITIVE_KEYS = frozenset({"password", "dataBase64", "data_base64", "token", "accessToken", "refreshToken", "download_url", "downloadUrl"})
MAX_STRING_LENGTH = 300
MAX_ITEMS = 20
MAX_DEPTH = 4


def sanitize_activity_details(value: object, depth: int = 0) -> object:
    """Recorta textos largos y quita contraseñas, tokens y archivos en base64 antes de guardar el log."""
    if depth > MAX_DEPTH:
        return "…"
    if isinstance(value, dict):
        return {
            str(key): ("[oculto]" if key in SENSITIVE_KEYS else sanitize_activity_details(item, depth + 1))
            for key, item in list(value.items())[:MAX_ITEMS]
        }
    if isinstance(value, list):
        return [sanitize_activity_details(item, depth + 1) for item in value[:MAX_ITEMS]]
    if isinstance(value, str):
        return value if len(value) <= MAX_STRING_LENGTH else f"{value[:MAX_STRING_LENGTH]}…"
    if value is None or isinstance(value, (bool, int, float)):
        return value
    return str(value)[:MAX_STRING_LENGTH]
