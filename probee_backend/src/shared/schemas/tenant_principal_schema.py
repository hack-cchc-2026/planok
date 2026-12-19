from pydantic import BaseModel

from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction


class TenantPrincipalSchema(BaseModel):
    """Usuario de organización autenticado, con sus permisos efectivos ya resueltos."""

    user_id: str
    tenant_id: str
    tenant_slug: str
    tenant_name: str
    name: str
    email: str
    enabled_modules: list[str]
    permissions: dict[str, list[str]]

    def has_permission(self, module: Module, action: PermissionAction) -> bool:
        return action.value in self.permissions.get(module.value, [])
