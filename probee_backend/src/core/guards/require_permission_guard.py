from collections.abc import Awaitable, Callable

from fastapi import Depends

from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.guards.get_current_tenant_user_guard import get_current_tenant_user
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


def require_any_permission(
    *required: tuple[Module, PermissionAction],
) -> Callable[..., Awaitable[TenantPrincipalSchema]]:
    """Deja pasar si el usuario tiene al menos uno de los permisos indicados."""

    async def check_permission(
        principal: TenantPrincipalSchema = Depends(get_current_tenant_user),
    ) -> TenantPrincipalSchema:
        if not any(principal.has_permission(module, action) for module, action in required):
            raise ForbiddenException()
        return principal

    return check_permission


def require_permission(
    module: Module,
    action: PermissionAction,
) -> Callable[..., Awaitable[TenantPrincipalSchema]]:
    return require_any_permission((module, action))
