"""Servidor de autorización OAuth 2.1 para conectar agentes MCP en nombre de cada usuario.

- Registro dinámico de clientes públicos (RFC 7591), sin secreto de cliente.
- Código de autorización con PKCE S256 obligatorio y redirect_uri exacto.
- Resource Indicators (RFC 8707): el token queda ligado a la URL MCP de una organización.
- Tokens de acceso cortos (JWT con audiencia propia) y tokens de renovación rotativos con detección de reúso.
"""

import asyncio
from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import uuid4

from src.core.config import settings
from src.modules.oauth.models.oauth_authorization_code_model import OAuthAuthorizationCode
from src.modules.oauth.models.oauth_client_model import OAuthClient
from src.modules.oauth.models.oauth_refresh_token_model import OAuthRefreshToken
from src.modules.oauth.repositories.oauth_authorization_code_repository import (
    OAuthAuthorizationCodeRepository,
)
from src.modules.oauth.repositories.oauth_client_repository import OAuthClientRepository
from src.modules.oauth.repositories.oauth_refresh_token_repository import (
    OAuthRefreshTokenRepository,
)
from src.modules.tenant.models.tenant_model import Tenant
from src.modules.tenant.repositories.find_tenant_by_slug_repository import (
    FindTenantBySlugRepository,
)
from src.modules.tenant_user.repositories.find_tenant_user_by_email_repository import (
    FindTenantUserByEmailRepository,
)
from src.modules.tenant_user.repositories.find_tenant_user_repository import (
    FindTenantUserRepository,
)
from src.shared.constants.oauth_constants import (
    ACCESS_TOKEN_MINUTES,
    AUTHORIZATION_CODE_MINUTES,
    AUTHORIZE_REQUEST_AUDIENCE,
    MAX_CLIENT_NAME_LENGTH,
    MAX_REDIRECT_URIS,
    MCP_TOKEN_TYPE,
    REFRESH_TOKEN_DAYS,
    SCOPE_WRITE,
)
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.helpers.auth.create_access_token_helper import create_access_token
from src.shared.helpers.auth.decode_access_token_helper import decode_access_token
from src.shared.helpers.auth.verify_password_helper import verify_password
from src.shared.helpers.oauth.oauth_helpers import (
    grant_scopes,
    hash_secret,
    is_valid_redirect_uri,
    mcp_resource_url,
    new_secret,
    slug_from_resource,
    verify_pkce_s256,
)
from src.shared.helpers.tenant_user.build_tenant_principal_helper import build_tenant_principal
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


class OAuthError(Exception):
    def __init__(self, error: str, description: str, status_code: int = 400):
        self.error = error
        self.description = description
        self.status_code = status_code
        super().__init__(description)


@dataclass
class AuthorizationRequest:
    client: OAuthClient
    redirect_uri: str
    state: str | None
    code_challenge: str
    scope: str | None
    tenant: Tenant | None
    resource: str | None

    def signed(self, now: datetime) -> str:
        return create_access_token(
            subject=self.client.client_id,
            audience=AUTHORIZE_REQUEST_AUDIENCE,
            secret=settings.jwt_secret,
            now=now,
            expires_in=timedelta(minutes=10),
            extra_claims={
                "redirect_uri": self.redirect_uri,
                "state": self.state,
                "code_challenge": self.code_challenge,
                "scope": self.scope,
                "tenant_slug": self.tenant.slug if self.tenant else None,
                "resource": self.resource,
            },
        )


class OAuthService:
    def __init__(self, session):
        self.session = session
        self.clients = OAuthClientRepository(session)
        self.codes = OAuthAuthorizationCodeRepository(session)
        self.refresh_tokens = OAuthRefreshTokenRepository(session)

    # ---------- registro dinámico ----------

    async def register_client(self, payload: dict, now: datetime) -> OAuthClient:
        redirect_uris = payload.get("redirect_uris")
        if not isinstance(redirect_uris, list) or not 1 <= len(redirect_uris) <= MAX_REDIRECT_URIS:
            raise OAuthError("invalid_redirect_uri", "redirect_uris debe tener de 1 a 5 URIs")
        if not all(isinstance(uri, str) and is_valid_redirect_uri(uri) for uri in redirect_uris):
            raise OAuthError("invalid_redirect_uri", "Las redirect_uris deben ser https o localhost")
        auth_method = payload.get("token_endpoint_auth_method", "none")
        if auth_method != "none":
            raise OAuthError("invalid_client_metadata", "Solo se admiten clientes públicos (token_endpoint_auth_method=none)")
        grant_types = payload.get("grant_types", ["authorization_code", "refresh_token"])
        if not isinstance(grant_types, list) or not set(grant_types) <= {"authorization_code", "refresh_token"}:
            raise OAuthError("invalid_client_metadata", "grant_types no admitido")

        name = str(payload.get("client_name") or "Agente MCP").strip()[:MAX_CLIENT_NAME_LENGTH]
        return await self.clients.save(
            OAuthClient(client_id=f"mcp_{uuid4().hex}", client_name=name, redirect_uris=redirect_uris, created_at=now)
        )

    # ---------- autorización ----------

    async def validate_authorization_request(self, params: dict) -> AuthorizationRequest:
        """Valida cliente y redirect_uri antes que nada: si fallan, no se redirige (se muestra un error)."""
        client = await self.clients.find(params.get("client_id") or "")
        if client is None:
            raise OAuthError("invalid_client", "El cliente no está registrado")
        redirect_uri = params.get("redirect_uri") or ""
        if redirect_uri not in client.redirect_uris:
            raise OAuthError("invalid_request", "La redirect_uri no coincide con la registrada")

        if params.get("response_type") != "code":
            raise OAuthError("unsupported_response_type", "Solo se admite response_type=code")
        challenge = params.get("code_challenge") or ""
        if params.get("code_challenge_method") != "S256" or not 43 <= len(challenge) <= 128:
            raise OAuthError("invalid_request", "PKCE con S256 es obligatorio")

        tenant = None
        resource = params.get("resource")
        if resource:
            slug = slug_from_resource(settings.public_base, resource)
            tenant = await FindTenantBySlugRepository(self.session).execute(slug) if slug else None
            if tenant is None or not tenant.is_active:
                raise OAuthError("invalid_target", "El recurso no corresponde a una organización activa")
            resource = mcp_resource_url(settings.public_base, tenant.slug)

        return AuthorizationRequest(
            client=client,
            redirect_uri=redirect_uri,
            state=params.get("state"),
            code_challenge=challenge,
            scope=params.get("scope"),
            tenant=tenant,
            resource=resource,
        )

    async def load_signed_request(self, signed_request: str) -> AuthorizationRequest:
        claims = decode_access_token(signed_request, AUTHORIZE_REQUEST_AUDIENCE, settings.jwt_secret)
        if claims is None:
            raise OAuthError("invalid_request", "La solicitud venció. Vuelve a conectar el agente")
        client = await self.clients.find(claims["sub"])
        if client is None or claims["redirect_uri"] not in client.redirect_uris:
            raise OAuthError("invalid_client", "El cliente no está registrado")
        tenant = None
        if claims.get("tenant_slug"):
            tenant = await FindTenantBySlugRepository(self.session).execute(claims["tenant_slug"])
        return AuthorizationRequest(
            client=client,
            redirect_uri=claims["redirect_uri"],
            state=claims.get("state"),
            code_challenge=claims["code_challenge"],
            scope=claims.get("scope"),
            tenant=tenant,
            resource=claims.get("resource"),
        )

    async def authenticate_user(self, tenant_slug: str, email: str, password: str) -> TenantPrincipalSchema | None:
        tenant = await FindTenantBySlugRepository(self.session).execute(tenant_slug.strip().lower())
        user = None
        if tenant is not None and tenant.is_active:
            user = await FindTenantUserByEmailRepository(self.session).execute(tenant.id, email.strip())
        is_valid = await asyncio.to_thread(verify_password, password, user.password_hash if user else None)
        if user is None or not is_valid or not user.is_active:
            return None
        return build_tenant_principal(user)

    async def issue_code(
        self,
        request: AuthorizationRequest,
        principal: TenantPrincipalSchema,
        now: datetime,
    ) -> tuple[str, str]:
        """Devuelve (código, scope otorgado)."""
        can_write = principal.has_permission(Module.MCP, PermissionAction.WRITE)
        scope = grant_scopes(request.scope, can_write)
        code = new_secret()
        await self.codes.save(
            OAuthAuthorizationCode(
                code_hash=hash_secret(code),
                client_id=request.client.client_id,
                tenant_id=principal.tenant_id,
                user_id=principal.user_id,
                redirect_uri=request.redirect_uri,
                code_challenge=request.code_challenge,
                scope=scope,
                resource=mcp_resource_url(settings.public_base, principal.tenant_slug),
                expires_at=now + timedelta(minutes=AUTHORIZATION_CODE_MINUTES),
            )
        )
        return code, scope

    # ---------- token ----------

    async def _issue_tokens(
        self,
        client_id: str,
        tenant_id: str,
        user_id: str,
        scope: str,
        resource: str,
        family_id: str,
        now: datetime,
    ) -> dict:
        access_token = create_access_token(
            subject=user_id,
            audience=resource,
            secret=settings.jwt_secret,
            now=now,
            expires_in=timedelta(minutes=ACCESS_TOKEN_MINUTES),
            extra_claims={"tid": tenant_id, "scope": scope, "client_id": client_id, "typ": MCP_TOKEN_TYPE},
        )
        refresh_token = new_secret()
        await self.refresh_tokens.save(
            OAuthRefreshToken(
                token_hash=hash_secret(refresh_token),
                family_id=family_id,
                client_id=client_id,
                tenant_id=tenant_id,
                user_id=user_id,
                scope=scope,
                resource=resource,
                created_at=now,
                expires_at=now + timedelta(days=REFRESH_TOKEN_DAYS),
            )
        )
        return {
            "access_token": access_token,
            "token_type": "Bearer",
            "expires_in": ACCESS_TOKEN_MINUTES * 60,
            "refresh_token": refresh_token,
            "scope": scope,
        }

    async def _ensure_user_can_connect(self, tenant_id: str, user_id: str) -> TenantPrincipalSchema:
        user = await FindTenantUserRepository(self.session).execute(tenant_id, user_id)
        if user is None or not user.is_active or not user.tenant.is_active:
            raise OAuthError("invalid_grant", "El usuario ya no tiene acceso")
        principal = build_tenant_principal(user)
        if not principal.has_permission(Module.MCP, PermissionAction.READ):
            raise OAuthError("invalid_grant", "El usuario ya no tiene permiso para conectar agentes")
        return principal

    async def exchange_code(self, form: dict, now: datetime) -> dict:
        code = await self.codes.consume(hash_secret(form.get("code") or ""), now)
        if code is None or code.expires_at < now:
            raise OAuthError("invalid_grant", "El código no es válido o ya se usó")
        if code.client_id != form.get("client_id") or code.redirect_uri != form.get("redirect_uri"):
            raise OAuthError("invalid_grant", "El código no corresponde a este cliente")
        if not verify_pkce_s256(form.get("code_verifier") or "", code.code_challenge):
            raise OAuthError("invalid_grant", "code_verifier no es válido")
        if form.get("resource") and form["resource"].rstrip("/") != code.resource:
            raise OAuthError("invalid_target", "El recurso no coincide con el autorizado")

        await self._ensure_user_can_connect(code.tenant_id, code.user_id)
        return await self._issue_tokens(
            code.client_id, code.tenant_id, code.user_id, code.scope, code.resource, str(uuid4()), now
        )

    async def refresh(self, form: dict, now: datetime) -> dict:
        token = await self.refresh_tokens.find(hash_secret(form.get("refresh_token") or ""))
        if token is None or token.client_id != form.get("client_id"):
            raise OAuthError("invalid_grant", "El token de renovación no es válido")
        if token.revoked_at is not None or token.expires_at < now:
            raise OAuthError("invalid_grant", "El token de renovación venció o fue revocado")
        if token.replaced_at is not None or not await self.refresh_tokens.mark_replaced(token.token_hash, now):
            # Reúso de un token ya rotado: puede ser robo. Se revoca toda la conexión.
            await self.refresh_tokens.revoke_family(token.family_id, now)
            raise OAuthError("invalid_grant", "El token de renovación ya se usó; la conexión se revocó")

        principal = await self._ensure_user_can_connect(token.tenant_id, token.user_id)
        can_write = principal.has_permission(Module.MCP, PermissionAction.WRITE)
        scope = grant_scopes(token.scope, can_write and SCOPE_WRITE in token.scope.split())
        return await self._issue_tokens(
            token.client_id, token.tenant_id, token.user_id, scope, token.resource, token.family_id, now
        )

    async def revoke(self, form: dict, now: datetime) -> None:
        token = await self.refresh_tokens.find(hash_secret(form.get("token") or ""))
        if token is not None and token.client_id == form.get("client_id"):
            await self.refresh_tokens.revoke_family(token.family_id, now)
