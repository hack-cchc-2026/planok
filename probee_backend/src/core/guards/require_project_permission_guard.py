from collections.abc import Awaitable, Callable

from fastapi import Depends, Query

from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.exceptions.not_found_exception import NotFoundException
from src.core.guards.get_current_tenant_user_guard import get_current_tenant_user
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


def require_any_project_permission(
    *required: tuple[Module, PermissionAction],
) -> Callable[..., Awaitable[TenantPrincipalSchema]]:
    """Para rutas /projects/{project_id}/...: valen los permisos de la organización más los de ese proyecto.

    Si la persona no tiene ningún permiso en el proyecto, el proyecto no existe para ella (404). Si tiene
    alguno pero no el que pide la ruta, 403. La ruta recibe a la persona con los permisos de ese proyecto,
    así los controles internos (montos, aprobar, editar) usan los mismos permisos.
    """

    async def check_project_permission(
        project_id: str,
        principal: TenantPrincipalSchema = Depends(get_current_tenant_user),
    ) -> TenantPrincipalSchema:
        return _check_in_project(principal, project_id, required)

    return check_project_permission


def _check_in_project(
    principal: TenantPrincipalSchema,
    project_id: str,
    required: tuple[tuple[Module, PermissionAction], ...],
) -> TenantPrincipalSchema:
    if not principal.can_see_project(project_id):
        raise NotFoundException(PROJECT_NOT_FOUND_MESSAGE)
    in_project = principal.for_project(project_id)
    if not any(in_project.has_permission(module, action) for module, action in required):
        raise ForbiddenException()
    return in_project


def require_project_permission_by_query(
    module: Module,
    action: PermissionAction,
) -> Callable[..., Awaitable[TenantPrincipalSchema]]:
    """Para rutas con ?projectId= opcional: con él, como /projects/{project_id}/... (404 o 403); sin él, los de la
    organización."""

    async def check_query_permission(
        project_id: str | None = Query(default=None, alias="projectId", max_length=50),
        principal: TenantPrincipalSchema = Depends(get_current_tenant_user),
    ) -> TenantPrincipalSchema:
        if project_id:
            return _check_in_project(principal, project_id, ((module, action),))
        if not principal.has_permission(module, action):
            raise ForbiddenException()
        return principal

    return check_query_permission


def require_project_permission(
    module: Module,
    action: PermissionAction,
) -> Callable[..., Awaitable[TenantPrincipalSchema]]:
    return require_any_project_permission((module, action))


def require_any_permission_in_some_project(
    *required: tuple[Module, PermissionAction],
) -> Callable[..., Awaitable[TenantPrincipalSchema]]:
    """Para lo que no es de un proyecto (listar proyectos): basta tenerlo en la organización o en algún proyecto."""

    async def check_permission(
        principal: TenantPrincipalSchema = Depends(get_current_tenant_user),
    ) -> TenantPrincipalSchema:
        if not any(principal.has_permission_in_some_project(module, action) for module, action in required):
            raise ForbiddenException()
        return principal

    return check_permission
