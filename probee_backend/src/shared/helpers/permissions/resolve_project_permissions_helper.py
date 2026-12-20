from collections.abc import Iterable, Mapping

from src.shared.constants.permission_group_constants import PROJECT_SCOPED_MODULES
from src.shared.helpers.permissions.resolve_effective_permissions_helper import (
    resolve_effective_permissions,
)


def resolve_project_permissions(
    granted_by_project: Mapping[str, Iterable[tuple[str, str]]],
    enabled_modules: Iterable[str],
) -> dict[str, dict[str, list[str]]]:
    """Permisos que se suman en cada proyecto: solo módulos de proyecto habilitados en la organización."""
    usable = set(enabled_modules) & {module.value for module in PROJECT_SCOPED_MODULES}
    resolved = {
        project_id: resolve_effective_permissions(granted, usable)
        for project_id, granted in granted_by_project.items()
    }
    return {project_id: permissions for project_id, permissions in sorted(resolved.items()) if permissions}
