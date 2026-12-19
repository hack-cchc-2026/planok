from datetime import datetime
from typing import Protocol, TypeVar

from src.shared.enums.project_status_enum import ProjectStatus


class ProjectLike(Protocol):
    id: str
    status: str
    created_at: datetime


ProjectT = TypeVar("ProjectT", bound=ProjectLike)


def pick_default_project(projects: list[ProjectT]) -> ProjectT | None:
    """Primer proyecto activo por fecha de creación. Lo usan las rutas antiguas sin projectId."""
    active_projects = [project for project in projects if project.status == ProjectStatus.ACTIVE.value]
    if not active_projects:
        return None

    return min(active_projects, key=lambda project: (project.created_at, project.id))
