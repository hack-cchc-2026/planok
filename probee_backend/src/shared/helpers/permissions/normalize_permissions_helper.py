from collections.abc import Mapping, Iterable

from src.shared.constants.module_catalog_constants import MODULE_CATALOG
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction


class InvalidPermissionError(ValueError):
    def __init__(self, module: str, action: str | None = None):
        self.module = module
        self.action = action
        super().__init__(f"invalid permission {module}:{action}")


def normalize_permissions(
    permissions: Mapping[str, Iterable[str]],
) -> dict[str, list[str]]:
    """Valida módulo y acción contra el catálogo, quita duplicados y ordena.

    Si un módulo tiene una acción distinta de lectura, se agrega la lectura,
    porque no se puede escribir ni aprobar lo que no se puede ver.
    """
    normalized: dict[str, list[str]] = {}
    for module_value, actions in permissions.items():
        try:
            module = Module(module_value)
        except ValueError as error:
            raise InvalidPermissionError(str(module_value)) from error
        allowed_actions = MODULE_CATALOG[module]["actions"]
        selected: set[PermissionAction] = set()
        for action_value in actions:
            try:
                action = PermissionAction(action_value)
            except ValueError as error:
                raise InvalidPermissionError(module.value, str(action_value)) from error
            if action not in allowed_actions:
                raise InvalidPermissionError(module.value, action.value)
            selected.add(action)
        if not selected:
            continue
        selected.add(PermissionAction.READ)
        normalized[module.value] = [action.value for action in PermissionAction if action in selected]
    return {module.value: normalized[module.value] for module in Module if module.value in normalized}
