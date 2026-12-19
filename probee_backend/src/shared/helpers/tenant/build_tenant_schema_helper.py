from src.modules.tenant.models.tenant_model import Tenant
from src.shared.schemas.tenant_schemas import TenantSchema


def build_tenant_schema(tenant: Tenant, user_count: int = 0) -> TenantSchema:
    return TenantSchema(
        id=tenant.id,
        slug=tenant.slug,
        name=tenant.name,
        is_active=tenant.is_active,
        enabled_modules=list(tenant.enabled_modules),
        created_at=tenant.created_at,
        user_count=user_count,
    )
