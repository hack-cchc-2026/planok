from fastapi import APIRouter, Depends, status

from src.core.guards.get_current_platform_admin_guard import get_current_platform_admin
from src.shared.helpers.tenant.build_module_catalog_helper import build_module_catalog
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema
from src.shared.schemas.tenant_schemas import ModuleCatalogItemSchema

router = APIRouter(tags=["platform"])


@router.get(
    "/platform/modules",
    response_model=list[ModuleCatalogItemSchema],
    status_code=status.HTTP_200_OK,
)
async def list_module_catalog(
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
) -> list[ModuleCatalogItemSchema]:
    return build_module_catalog()
