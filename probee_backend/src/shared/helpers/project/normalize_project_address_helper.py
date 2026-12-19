def normalize_project_address(address: str | None) -> str | None:
    """Dirección sin espacios sobrantes; vacía se guarda como sin dirección."""
    if address is None:
        return None
    cleaned = address.strip()
    return cleaned or None
