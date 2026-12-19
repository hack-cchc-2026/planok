from fastapi import APIRouter, Depends, status

from src.core.config import settings
from src.core.guards.get_current_platform_admin_guard import get_current_platform_admin
from src.shared.constants.oauth_constants import SUPPORTED_SCOPES
from src.shared.schemas.api_schema import ApiSchema
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema

router = APIRouter(tags=["platform"])


class PlatformIntegrationsSchema(ApiSchema):
    assistant_provider: str
    assistant_model: str | None
    storage_backend: str
    public_base_url: str
    oauth_issuer: str
    mcp_scopes: list[str]


@router.get("/platform/integrations", response_model=PlatformIntegrationsSchema, status_code=status.HTTP_200_OK)
async def get_platform_integrations(
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
) -> PlatformIntegrationsSchema:
    return PlatformIntegrationsSchema(
        assistant_provider=settings.assistant_provider,
        assistant_model=settings.bedrock_model_id if settings.assistant_provider != "disabled" else None,
        storage_backend=settings.storage_backend,
        public_base_url=settings.public_base,
        oauth_issuer=settings.public_base,
        mcp_scopes=list(SUPPORTED_SCOPES),
    )
