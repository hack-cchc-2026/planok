from src.core.config import settings
from src.core.exceptions.not_found_exception import NotFoundException


async def require_demo_reset_enabled() -> None:
    """Oculta el reinicio de la demo con un 404 cuando ENABLE_DEMO_RESET está apagado."""
    if not settings.enable_demo_reset:
        raise NotFoundException()
