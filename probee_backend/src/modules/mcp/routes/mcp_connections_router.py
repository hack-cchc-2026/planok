from datetime import datetime, timezone

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import settings
from src.core.database import get_session
from src.core.exceptions.not_found_exception import NotFoundException
from src.core.guards.get_current_platform_admin_guard import get_current_platform_admin
from src.core.guards.require_permission_guard import require_permission
from src.modules.oauth.repositories.oauth_refresh_token_repository import (
    OAuthRefreshTokenRepository,
)
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.shared.constants.oauth_constants import SUPPORTED_SCOPES
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.helpers.oauth.oauth_helpers import mcp_resource_url
from src.shared.schemas.api_schema import ApiSchema
from src.shared.schemas.platform_principal_schema import PlatformPrincipalSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["mcp"])


class McpConnectionSchema(ApiSchema):
    user_id: str
    client_id: str
    client_name: str
    scope: str
    connected_at: datetime
    last_used_at: datetime


class McpInfoSchema(ApiSchema):
    mcp_url: str
    scopes: list[str]
    can_write: bool
    connections: list[McpConnectionSchema]


@router.get("/mcp/connections", response_model=McpInfoSchema, status_code=status.HTTP_200_OK)
async def list_my_mcp_connections(
    principal: TenantPrincipalSchema = Depends(require_permission(Module.MCP, PermissionAction.READ)),
    session: AsyncSession = Depends(get_session),
) -> McpInfoSchema:
    rows = await OAuthRefreshTokenRepository(session).list_active_connections(
        principal.tenant_id, principal.user_id, datetime.now(timezone.utc)
    )
    return McpInfoSchema(
        mcp_url=mcp_resource_url(settings.public_base, principal.tenant_slug),
        scopes=list(SUPPORTED_SCOPES),
        can_write=principal.has_permission(Module.MCP, PermissionAction.WRITE),
        connections=[McpConnectionSchema.model_validate(row) for row in rows],
    )


@router.delete("/mcp/connections/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_my_mcp_connection(
    client_id: str,
    principal: TenantPrincipalSchema = Depends(require_permission(Module.MCP, PermissionAction.READ)),
    session: AsyncSession = Depends(get_session),
) -> None:
    revoked = await OAuthRefreshTokenRepository(session).revoke_user_client(
        principal.tenant_id, principal.user_id, client_id, datetime.now(timezone.utc)
    )
    if revoked == 0:
        raise NotFoundException("No hay una conexión activa con ese agente")


@router.get("/platform/tenants/{tenant_id}/mcp", response_model=McpInfoSchema, status_code=status.HTTP_200_OK)
async def platform_mcp_info(
    tenant_id: str,
    principal: PlatformPrincipalSchema = Depends(get_current_platform_admin),
    session: AsyncSession = Depends(get_session),
) -> McpInfoSchema:
    tenant = await FindTenantRepository(session).execute(tenant_id)
    if tenant is None:
        raise NotFoundException("No se encontró la organización")
    rows = await OAuthRefreshTokenRepository(session).list_active_connections(
        tenant_id, None, datetime.now(timezone.utc)
    )
    return McpInfoSchema(
        mcp_url=mcp_resource_url(settings.public_base, tenant.slug),
        scopes=list(SUPPORTED_SCOPES),
        can_write=True,
        connections=[McpConnectionSchema.model_validate(row) for row in rows],
    )
