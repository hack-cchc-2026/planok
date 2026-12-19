from src.core.exceptions.forbidden_exception import ForbiddenException
from src.modules.tenant_user.services.tenant_user_messages import (
    CANNOT_EDIT_SELF_MESSAGE,
    CANNOT_GRANT_MESSAGE,
    CANNOT_MANAGE_MESSAGE,
)
from src.shared.helpers.permissions.is_permission_subset_helper import is_permission_subset
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


def check_grantor_scope(
    grantor: TenantPrincipalSchema | None,
    target_user_id: str | None,
    target_permissions: dict[str, list[str]],
    requested_permissions: dict[str, list[str]] | None = None,
    is_self_restricted: bool = True,
) -> None:
    """Reglas para usuarios de organización que administran a otros (los administradores de
    plataforma no pasan grantor y no tienen estas restricciones)."""
    if grantor is None:
        return
    if is_self_restricted and target_user_id == grantor.user_id:
        raise ForbiddenException(CANNOT_EDIT_SELF_MESSAGE)
    if not is_permission_subset(target_permissions, grantor.permissions):
        raise ForbiddenException(CANNOT_MANAGE_MESSAGE)
    if requested_permissions is not None and not is_permission_subset(
        requested_permissions, grantor.permissions
    ):
        raise ForbiddenException(CANNOT_GRANT_MESSAGE)
