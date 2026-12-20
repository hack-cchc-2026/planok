from src.shared.schemas.auth_schemas import TenantSummarySchema, TenantUserProfileSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


def build_tenant_user_profile(principal: TenantPrincipalSchema) -> TenantUserProfileSchema:
    return TenantUserProfileSchema(
        id=principal.user_id,
        name=principal.name,
        email=principal.email,
        company=principal.company,
        tenant=TenantSummarySchema(
            id=principal.tenant_id,
            slug=principal.tenant_slug,
            name=principal.tenant_name,
        ),
        enabled_modules=principal.enabled_modules,
        permissions=principal.base_permissions(),
        project_permissions=principal.project_permissions,
    )
