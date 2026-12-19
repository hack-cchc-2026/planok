from fastapi import APIRouter, Depends, status

from src.core.guards.get_current_platform_admin_guard import get_current_platform_admin
from src.shared.schemas.auth_schemas import PlatformAdminProfileSchema
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema

router = APIRouter(tags=["platform"])


@router.get(
    "/platform/auth/me",
    response_model=PlatformAdminProfileSchema,
    status_code=status.HTTP_200_OK,
)
async def get_platform_me(
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
) -> PlatformAdminProfileSchema:
    return PlatformAdminProfileSchema(
        id=principal.admin_id,
        name=principal.name,
        email=principal.email,
    )
