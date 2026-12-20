from src.modules.tenant_user.models.tenant_user_model import TenantUser
from src.shared.helpers.permissions.resolve_effective_permissions_helper import (
    resolve_effective_permissions,
)
from src.shared.schemas.tenant_user_schemas import TenantUserSchema


def build_tenant_user_schema(user: TenantUser) -> TenantUserSchema:
    """Muestra los permisos otorgados (incluidos los de módulos hoy deshabilitados)."""
    all_modules = {module for module, _ in user.granted_permissions()}
    return TenantUserSchema(
        id=user.id,
        name=user.name,
        email=user.email,
        company=user.company,
        is_active=user.is_active,
        created_at=user.created_at,
        permissions=resolve_effective_permissions(user.granted_permissions(), all_modules),
        project_permissions={
            project_id: resolve_effective_permissions(granted, {module for module, _ in granted})
            for project_id, granted in sorted(user.granted_project_permissions().items())
        },
    )
