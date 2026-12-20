from pydantic import BaseModel, Field

from src.shared.constants.permission_group_constants import PROJECT_SCOPED_MODULES
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.helpers.permissions.merge_permissions_helper import merge_permissions


class TenantPrincipalSchema(BaseModel):
    """Usuario de organización autenticado, con sus permisos efectivos ya resueltos.

    `permissions` son los que valen en la petición: los de la organización o, si la petición es de un
    proyecto (`project_id`), los de la organización más los que se le dieron en ese proyecto.
    """

    user_id: str
    tenant_id: str
    tenant_slug: str
    tenant_name: str
    name: str
    email: str
    company: str | None = None
    enabled_modules: list[str]
    permissions: dict[str, list[str]]
    organization_permissions: dict[str, list[str]] | None = None
    project_permissions: dict[str, dict[str, list[str]]] = Field(default_factory=dict)
    project_id: str | None = None

    def has_permission(self, module: Module, action: PermissionAction) -> bool:
        return action.value in self.permissions.get(module.value, [])

    def base_permissions(self) -> dict[str, list[str]]:
        return self.permissions if self.organization_permissions is None else self.organization_permissions

    def for_project(self, project_id: str) -> "TenantPrincipalSchema":
        """El mismo usuario con los permisos que tiene en ese proyecto."""
        base = self.base_permissions()
        return self.model_copy(
            update={
                "organization_permissions": base,
                "permissions": merge_permissions(base, self.project_permissions.get(project_id, {})),
                "project_id": project_id,
            }
        )

    def has_permission_in_some_project(self, module: Module, action: PermissionAction) -> bool:
        """Para lo que no es de un proyecto (listar proyectos, ofrecer herramientas): la organización o algún proyecto."""
        return any(
            action.value in permissions.get(module.value, [])
            for permissions in (self.base_permissions(), *self.project_permissions.values())
        )

    def visible_project_ids(self) -> set[str] | None:
        """None si ve todos los proyectos (tiene algún permiso de proyecto en la organización); si no, los suyos."""
        project_modules = {module.value for module in PROJECT_SCOPED_MODULES}
        if any(self.base_permissions().get(module) for module in project_modules):
            return None
        return {project_id for project_id, permissions in self.project_permissions.items() if permissions}

    def can_see_project(self, project_id: str) -> bool:
        visible = self.visible_project_ids()
        return visible is None or project_id in visible
