from src.core.exceptions.conflict_exception import ConflictException
from src.shared.constants.plan_sheet_constants import SHEET_ARCHIVED_MESSAGE
from src.shared.enums.project_status_enum import ProjectStatus


def ensure_project_is_editable(project_status: str) -> None:
    """Láminas y recintos se pueden cambiar en borrador y activo; un proyecto archivado queda fijo."""
    if project_status == ProjectStatus.ARCHIVED.value:
        raise ConflictException(SHEET_ARCHIVED_MESSAGE)
