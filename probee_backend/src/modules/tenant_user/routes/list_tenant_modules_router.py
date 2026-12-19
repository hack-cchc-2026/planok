from fastapi import APIRouter, Depends, status

from src.core.guards.get_current_tenant_user_guard import get_current_tenant_user
from src.shared.helpers.tenant.build_module_catalog_helper import build_module_catalog
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.shared.schemas.tenant_schemas import ModuleCatalogItemSchema

router = APIRouter(tags=["users"])


@router.get(
    "/modules",
    response_model=list[ModuleCatalogItemSchema],
    status_code=status.HTTP_200_OK,
)
async def list_tenant_modules(
    principal: TenantPrincipalSchema = Depends(get_current_tenant_user),
) -> list[ModuleCatalogItemSchema]:
    return build_module_catalog(principal.enabled_modules)
