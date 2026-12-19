from fastapi import APIRouter, Depends, status

from src.core.guards.get_current_tenant_user_guard import get_current_tenant_user
from src.shared.helpers.tenant_user.build_tenant_user_profile_helper import (
    build_tenant_user_profile,
)
from src.shared.schemas.auth_schemas import TenantUserProfileSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["auth"])


@router.get(
    "/auth/me",
    response_model=TenantUserProfileSchema,
    status_code=status.HTTP_200_OK,
)
async def get_me(
    principal: TenantPrincipalSchema = Depends(get_current_tenant_user),
) -> TenantUserProfileSchema:
    return build_tenant_user_profile(principal)
