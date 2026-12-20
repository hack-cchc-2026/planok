from src.modules.tenant_user.models.tenant_user_model import TenantUser
from src.shared.helpers.permissions.resolve_effective_permissions_helper import (
    resolve_effective_permissions,
)
from src.shared.helpers.permissions.resolve_project_permissions_helper import (
    resolve_project_permissions,
)
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


def build_tenant_principal(user: TenantUser) -> TenantPrincipalSchema:
    return TenantPrincipalSchema(
        user_id=user.id,
        tenant_id=user.tenant.id,
        tenant_slug=user.tenant.slug,
        tenant_name=user.tenant.name,
        name=user.name,
        email=user.email,
        company=user.company,
        enabled_modules=list(user.tenant.enabled_modules),
        permissions=resolve_effective_permissions(
            user.granted_permissions(),
            user.tenant.enabled_modules,
        ),
        project_permissions=resolve_project_permissions(
            user.granted_project_permissions(),
            user.tenant.enabled_modules,
        ),
    )
