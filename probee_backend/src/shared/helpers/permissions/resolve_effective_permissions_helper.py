from collections.abc import Iterable

from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction


def resolve_effective_permissions(
    granted: Iterable[tuple[str, str]],
    enabled_modules: Iterable[str],
) -> dict[str, list[str]]:
    """Permisos que el usuario puede usar: los otorgados sobre módulos habilitados en su organización."""
    enabled = set(enabled_modules)
    by_module: dict[str, set[str]] = {}
    for module, action in granted:
        if module in enabled:
            by_module.setdefault(module, set()).add(action)
    return {
        module.value: [action.value for action in PermissionAction if action.value in by_module[module.value]]
        for module in Module
        if module.value in by_module
    }
