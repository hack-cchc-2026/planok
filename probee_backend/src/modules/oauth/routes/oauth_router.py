from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import settings
from src.core.database import get_session
from src.modules.activity.services.record_activity_service import record_activity
from src.modules.oauth.services.oauth_service import OAuthError, OAuthService
from src.modules.oauth.services.render_consent_page_helper import (
    render_consent_page,
    render_error_page,
)
from src.modules.tenant.repositories.find_tenant_by_slug_repository import (
    FindTenantBySlugRepository,
)
from src.shared.constants.oauth_constants import SUPPORTED_SCOPES
from src.shared.enums.activity_channel_enum import ActivityChannel
from src.shared.enums.activity_status_enum import ActivityStatus
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.helpers.oauth.oauth_helpers import append_query, mcp_resource_url
from src.shared.schemas.activity_schemas import ActivityEntrySchema

router = APIRouter(tags=["oauth"])

NO_STORE = {"Cache-Control": "no-store", "Pragma": "no-cache"}
# La pantalla de consentimiento no se puede incrustar en otro sitio (clickjacking).
PAGE_HEADERS = {
    **NO_STORE,
    "X-Frame-Options": "DENY",
    "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; img-src data:; form-action 'self' https: http://localhost:* http://127.0.0.1:*; frame-ancestors 'none'",
    "Referrer-Policy": "no-referrer",
}


def _oauth_error(error: OAuthError) -> JSONResponse:
    return JSONResponse(
        {"error": error.error, "error_description": error.description},
        status_code=error.status_code,
        headers=NO_STORE,
    )


def _now() -> datetime:
    return datetime.now(timezone.utc)


@router.get("/.well-known/oauth-protected-resource/mcp/{tenant_slug}")
async def protected_resource_metadata(tenant_slug: str, session: AsyncSession = Depends(get_session)) -> JSONResponse:
    tenant = await FindTenantBySlugRepository(session).execute(tenant_slug.lower())
    if tenant is None or not tenant.is_active or Module.MCP.value not in tenant.enabled_modules:
        return JSONResponse({"error": "not_found"}, status_code=404)
    return JSONResponse(
        {
            "resource": mcp_resource_url(settings.public_base, tenant.slug),
            "authorization_servers": [settings.public_base],
            "scopes_supported": list(SUPPORTED_SCOPES),
            "bearer_methods_supported": ["header"],
            "resource_name": f"Probee · {tenant.name}",
        }
    )


@router.get("/.well-known/oauth-authorization-server")
async def authorization_server_metadata() -> JSONResponse:
    base = settings.public_base
    return JSONResponse(
        {
            "issuer": base,
            "authorization_endpoint": f"{base}/oauth/authorize",
            "token_endpoint": f"{base}/oauth/token",
            "registration_endpoint": f"{base}/oauth/register",
            "revocation_endpoint": f"{base}/oauth/revoke",
            "response_types_supported": ["code"],
            "grant_types_supported": ["authorization_code", "refresh_token"],
            "code_challenge_methods_supported": ["S256"],
            "token_endpoint_auth_methods_supported": ["none"],
            "revocation_endpoint_auth_methods_supported": ["none"],
            "scopes_supported": list(SUPPORTED_SCOPES),
            "authorization_response_iss_parameter_supported": True,
        }
    )


@router.post("/oauth/register")
async def register_client(request: Request, session: AsyncSession = Depends(get_session)) -> JSONResponse:
    try:
        payload = await request.json()
        if not isinstance(payload, dict):
            raise OAuthError("invalid_client_metadata", "El cuerpo debe ser un objeto JSON")
        client = await OAuthService(session).register_client(payload, _now())
    except OAuthError as error:
        return _oauth_error(error)
    except ValueError:
        return _oauth_error(OAuthError("invalid_client_metadata", "El cuerpo debe ser JSON"))
    return JSONResponse(
        {
            "client_id": client.client_id,
            "client_id_issued_at": int(client.created_at.timestamp()),
            "client_name": client.client_name,
            "redirect_uris": client.redirect_uris,
            "grant_types": ["authorization_code", "refresh_token"],
            "response_types": ["code"],
            "token_endpoint_auth_method": "none",
        },
        status_code=201,
        headers=NO_STORE,
    )


@router.get("/oauth/authorize")
async def authorize_page(request: Request, session: AsyncSession = Depends(get_session)) -> Response:
    service = OAuthService(session)
    try:
        authorization = await service.validate_authorization_request(dict(request.query_params))
    except OAuthError as error:
        return HTMLResponse(render_error_page(error.description), status_code=400, headers=PAGE_HEADERS)

    page = render_consent_page(
        authorization.client.client_name,
        authorization.redirect_uri,
        authorization.tenant.slug if authorization.tenant else None,
        authorization.tenant.name if authorization.tenant else None,
        authorization.scope,
        authorization.signed(_now()),
    )
    return HTMLResponse(page, headers=PAGE_HEADERS)


@router.post("/oauth/authorize")
async def authorize_submit(request: Request, session: AsyncSession = Depends(get_session)) -> Response:
    form = await request.form()
    service = OAuthService(session)
    now = _now()
    try:
        authorization = await service.load_signed_request(str(form.get("request") or ""))
    except OAuthError as error:
        return HTMLResponse(render_error_page(error.description), status_code=400, headers=PAGE_HEADERS)

    if form.get("decision") != "allow":
        location = append_query(
            authorization.redirect_uri,
            {"error": "access_denied", "state": authorization.state, "iss": settings.public_base},
        )
        return RedirectResponse(location, status_code=303, headers=NO_STORE)

    tenant_slug = authorization.tenant.slug if authorization.tenant else str(form.get("tenant_slug") or "")
    email = str(form.get("email") or "")
    principal = await service.authenticate_user(tenant_slug, email, str(form.get("password") or ""))

    def retry(message: str) -> HTMLResponse:
        page = render_consent_page(
            authorization.client.client_name,
            authorization.redirect_uri,
            authorization.tenant.slug if authorization.tenant else None,
            authorization.tenant.name if authorization.tenant else None,
            authorization.scope,
            authorization.signed(now),
            email=email,
            error=message,
        )
        return HTMLResponse(page, status_code=401, headers=PAGE_HEADERS)

    if principal is None:
        return retry("El correo, la contraseña o la organización no son correctos")
    if not principal.has_permission(Module.MCP, PermissionAction.READ):
        await record_activity(
            ActivityEntrySchema(
                tenant_id=principal.tenant_id,
                user_id=principal.user_id,
                user_name=principal.name,
                user_email=principal.email,
                channel=ActivityChannel.MCP,
                action="oauth.authorize",
                module="mcp",
                summary=f"Intentó conectar el agente «{authorization.client.client_name}» sin permiso",
                status=ActivityStatus.DENIED,
            )
        )
        return retry("Tu cuenta no tiene permiso para conectar agentes. Pídelo a quien administra tu organización.")

    code, scope = await service.issue_code(authorization, principal, now)
    await record_activity(
        ActivityEntrySchema(
            tenant_id=principal.tenant_id,
            user_id=principal.user_id,
            user_name=principal.name,
            user_email=principal.email,
            channel=ActivityChannel.MCP,
            action="oauth.authorize",
            module="mcp",
            summary=f"Conectó el agente «{authorization.client.client_name}»",
            details={"clientId": authorization.client.client_id, "scope": scope},
        )
    )
    location = append_query(
        authorization.redirect_uri,
        {"code": code, "state": authorization.state, "iss": settings.public_base},
    )
    return RedirectResponse(location, status_code=303, headers=NO_STORE)


@router.post("/oauth/token")
async def token(request: Request, session: AsyncSession = Depends(get_session)) -> JSONResponse:
    form = {key: str(value) for key, value in (await request.form()).items()}
    service = OAuthService(session)
    try:
        grant_type = form.get("grant_type")
        if grant_type == "authorization_code":
            tokens = await service.exchange_code(form, _now())
        elif grant_type == "refresh_token":
            tokens = await service.refresh(form, _now())
        else:
            raise OAuthError("unsupported_grant_type", "grant_type no admitido")
    except OAuthError as error:
        return _oauth_error(error)
    return JSONResponse(tokens, headers=NO_STORE)


@router.post("/oauth/revoke")
async def revoke(request: Request, session: AsyncSession = Depends(get_session)) -> Response:
    form = {key: str(value) for key, value in (await request.form()).items()}
    await OAuthService(session).revoke(form, _now())
    return Response(status_code=200, headers=NO_STORE)
