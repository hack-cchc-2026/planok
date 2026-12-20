from collections.abc import Iterable, Mapping

from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction


def merge_permissions(*permission_maps: Mapping[str, Iterable[str]]) -> dict[str, list[str]]:
    """Une permisos (los de la organización y los de un proyecto) en el orden del catálogo."""
    merged: dict[str, set[str]] = {}
    for permissions in permission_maps:
        for module, actions in permissions.items():
            merged.setdefault(module, set()).update(actions)
    return {
        module.value: [action.value for action in PermissionAction if action.value in merged[module.value]]
        for module in Module
        if merged.get(module.value)
    }
