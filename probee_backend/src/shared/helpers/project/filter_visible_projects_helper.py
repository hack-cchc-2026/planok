from collections.abc import Collection
from typing import Protocol, TypeVar


class HasId(Protocol):
    id: str


ProjectT = TypeVar("ProjectT", bound=HasId)


def filter_visible_projects(projects: list[ProjectT], visible_project_ids: Collection[str] | None) -> list[ProjectT]:
    """Los proyectos que el usuario puede abrir. None: todos (tiene permisos en toda la organización)."""
    if visible_project_ids is None:
        return projects
    return [project for project in projects if project.id in visible_project_ids]
