from src.core.exceptions.conflict_exception import ConflictException
from src.shared.constants.project_import_constants import IMPORT_ONLY_DRAFT_MESSAGE
from src.shared.enums.project_status_enum import ProjectStatus


def ensure_project_is_draft(project_status: str) -> None:
    """Las partidas de un proyecto se cargan o reemplazan solo mientras está en borrador."""
    if project_status != ProjectStatus.DRAFT.value:
        raise ConflictException(IMPORT_ONLY_DRAFT_MESSAGE)
