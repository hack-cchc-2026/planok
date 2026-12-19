from src.core.exceptions.conflict_exception import ConflictException
from src.shared.constants.project_constants import PROJECT_ARCHIVED_EVIDENCE_MESSAGE
from src.shared.enums.project_status_enum import ProjectStatus


def ensure_project_accepts_evidence(project_status: str) -> None:
    """Un proyecto archivado queda fijo: no recibe evidencias nuevas ni archivos adjuntos."""
    if project_status == ProjectStatus.ARCHIVED.value:
        raise ConflictException(PROJECT_ARCHIVED_EVIDENCE_MESSAGE)
