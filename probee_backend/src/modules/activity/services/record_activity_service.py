import logging
from datetime import datetime, timezone

from src.core.database import async_session_factory
from src.modules.activity.repositories.record_activity_repository import (
    RecordActivityRepository,
)
from src.shared.schemas.activity_schemas import ActivityEntrySchema

logger = logging.getLogger(__name__)


async def record_activity(entry: ActivityEntrySchema) -> None:
    """Guarda el registro en su propia sesión, para que no se pierda si la acción falla.

    Un error al registrar no debe romper la acción de la persona; solo se informa en el log del servidor.
    """
    try:
        async with async_session_factory() as session:
            await RecordActivityRepository(session).execute(entry, datetime.now(timezone.utc))
    except Exception as error:
        logger.error("Activity record failed: error_type=%s", type(error).__name__)
