"""Servidor MCP por organización (transporte Streamable HTTP, respuestas JSON, sin sesión).

POST /mcp/{slug} recibe un mensaje JSON-RPC. Cada solicitud exige un token OAuth del usuario emitido para
esta URL (audiencia), y en cada una se vuelven a leer usuario, organización y permisos.
"""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse, Response
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.clients.storage_client import get_storage_client
from src.core.config import settings
from src.core.database import get_session
from src.modules.agent_tools.services.execute_tool_service import execute_tool
from src.modules.agent_tools.services.tool_registry import (
    TOOLS_BY_NAME,
    ToolContext,
    available_tools,
)
from src.modules.tenant_user.repositories.find_tenant_user_repository import (
    FindTenantUserRepository,
)
from src.shared.constants.oauth_constants import (
    MCP_PROTOCOL_VERSIONS,
    MCP_TOKEN_TYPE,
    SCOPE_READ,
    SCOPE_WRITE,
    SUPPORTED_SCOPES,
)
from src.shared.enums.activity_channel_enum import ActivityChannel
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.helpers.auth.decode_access_token_helper import decode_access_token
from src.shared.helpers.oauth.oauth_helpers import mcp_resource_url
from src.shared.helpers.tenant_user.build_tenant_principal_helper import build_tenant_principal
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["mcp"])

SERVER_INFO = {"name": "probee", "title": "Probee", "version": settings.app_version}
INSTRUCTIONS = (
    "Probee verifica el avance de una obra con evidencia fotográfica. Las reglas y los cálculos los hace "
    "el servidor: no inventes avances ni estados. Antes de registrar, corregir o revisar algo, confirma con la persona. Solo puedes hacer lo que sus permisos de organización permiten. Para registrar una evidencia, la forma recomendada es request_capture_link: acuerda con la persona la partida, el resultado, los criterios y un comentario, crea el enlace y entrégalo tal cual; la persona lo abre en su teléfono, toma la foto o el video y la ubicación la entrega el GPS del dispositivo. No le pidas que suba archivos al chat para eso. Cuando diga que terminó, usa get_capture_status. Si la persona manda un video o una foto por el chat, súbelo con upload_media; si no trae GPS (casi siempre pasa en el chat), crea el enlace con request_capture_link pasando ese fileId en mediaFileIds, para que el archivo quede incluido y la foto con ubicación se tome en el teléfono. Si la persona ya adjuntó archivos en el chat, sube cada uno con upload_media pasando el adjunto en el parámetro file (no lo conviertas a base64) y usa el fileId que devuelve en create_evidence. Las evidencias se georreferencian solo con el GPS que traen los archivos. No pidas, escribas ni inventes coordenadas: si un archivo no trae GPS, la evidencia queda marcada sin ubicación y lo decide quien revisa. "
    "Todas tus acciones quedan en el registro de actividad del usuario."
)


def _metadata_url(tenant_slug: str) -> str:
    return f"{settings.public_base}/.well-known/oauth-protected-resource/mcp/{tenant_slug}"


# El desafío inicial ofrece todos los alcances: el servidor otorga solo los que el usuario puede usar según su RBAC
# (sin mcp:write queda solo lectura). Si se ofreciera solo lectura, clientes como ChatGPT no pedirían escritura.
ALL_SCOPES = " ".join(SUPPORTED_SCOPES)


def _challenge(tenant_slug: str, status_code: int, error: str | None = None, scope: str = ALL_SCOPES) -> Response:
    parts = [f'resource_metadata="{_metadata_url(tenant_slug)}"', f'scope="{scope}"']
    if error:
        parts.insert(0, f'error="{error}"')
    return JSONResponse(
        {"error": error or "unauthorized"},
        status_code=status_code,
        headers={"WWW-Authenticate": "Bearer " + ", ".join(parts)},
    )


def _rpc_result(message_id, result: dict) -> JSONResponse:
    return JSONResponse({"jsonrpc": "2.0", "id": message_id, "result": result})


def _rpc_error(message_id, code: int, message: str) -> JSONResponse:
    return JSONResponse({"jsonrpc": "2.0", "id": message_id, "error": {"code": code, "message": message}})


async def _authenticate(
    request: Request,
    tenant_slug: str,
    session: AsyncSession,
) -> tuple[TenantPrincipalSchema, set[str]] | None:
    header = request.headers.get("authorization", "")
    if not header.lower().startswith("bearer "):
        return None
    claims = decode_access_token(header[7:].strip(), mcp_resource_url(settings.public_base, tenant_slug), settings.jwt_secret)
    if claims is None or claims.get("typ") != MCP_TOKEN_TYPE or not isinstance(claims.get("tid"), str):
        return None
    user = await FindTenantUserRepository(session).execute(claims["tid"], claims["sub"])
    if user is None or not user.is_active or not user.tenant.is_active or user.tenant.slug != tenant_slug:
        return None
    principal = build_tenant_principal(user)
    if not principal.has_permission(Module.MCP, PermissionAction.READ):
        return None
    return principal, set(str(claims.get("scope", "")).split())


def _tool_descriptor(tool) -> dict:
    descriptor = {
        "name": tool.name,
        "title": tool.title,
        "description": tool.description,
        "inputSchema": tool.input_schema(),
        "annotations": {**tool.annotations, "title": tool.title},
    }
    if tool.meta:
        descriptor["_meta"] = tool.meta
    return descriptor


@router.post("/mcp/{tenant_slug}")
async def mcp_endpoint(tenant_slug: str, request: Request, session: AsyncSession = Depends(get_session)) -> Response:
    tenant_slug = tenant_slug.lower()

    # Protección contra DNS rebinding: si llega un Origin de navegador, debe ser conocido.
    origin = request.headers.get("origin")
    if origin and origin.rstrip("/") not in settings.mcp_allowed_origins:
        return JSONResponse({"error": "origin_not_allowed"}, status_code=403)

    auth = await _authenticate(request, tenant_slug, session)
    if auth is None:
        return _challenge(tenant_slug, 401, "invalid_token" if request.headers.get("authorization") else None)
    principal, scopes = auth
    can_write = SCOPE_WRITE in scopes and principal.has_permission(Module.MCP, PermissionAction.WRITE)

    try:
        message = await request.json()
    except ValueError:
        return _rpc_error(None, -32700, "JSON no válido")
    if not isinstance(message, dict) or message.get("jsonrpc") != "2.0" or "method" not in message:
        return _rpc_error(None, -32600, "Solicitud JSON-RPC no válida")

    method = message["method"]
    message_id = message.get("id")
    params = message.get("params") or {}

    # Notificaciones (sin id): se aceptan sin respuesta.
    if "id" not in message:
        return Response(status_code=202)

    if method == "initialize":
        requested = params.get("protocolVersion")
        version = requested if requested in MCP_PROTOCOL_VERSIONS else MCP_PROTOCOL_VERSIONS[0]
        return _rpc_result(
            message_id,
            {
                "protocolVersion": version,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {**SERVER_INFO, "title": f"Probee · {principal.tenant_name}"},
                "instructions": INSTRUCTIONS,
            },
        )

    if method == "ping":
        return _rpc_result(message_id, {})

    if method == "tools/list":
        return _rpc_result(
            message_id,
            {"tools": [_tool_descriptor(tool) for tool in available_tools(principal, allow_write=can_write)]},
        )

    if method == "tools/call":
        name = str(params.get("name") or "")
        arguments = params.get("arguments") or {}
        tool = TOOLS_BY_NAME.get(name)
        if tool is not None and tool.is_write and SCOPE_WRITE not in scopes and principal.has_permission(Module.MCP, PermissionAction.WRITE):
            # El usuario podría escribir pero el token no lo permite: se pide ampliar el permiso (step-up).
            return _challenge(tenant_slug, 403, "insufficient_scope", f"{SCOPE_READ} {SCOPE_WRITE}")
        if not isinstance(arguments, dict):
            return _rpc_error(message_id, -32602, "arguments debe ser un objeto")

        context = ToolContext(session, principal, get_storage_client(), datetime.now(timezone.utc), channel=ActivityChannel.MCP.value)
        result = await execute_tool(name, arguments, context, ActivityChannel.MCP, allow_write=can_write)
        return _rpc_result(
            message_id,
            {
                "content": [{"type": "text", "text": result.as_text()}],
                "structuredContent": result.data,
                "isError": result.is_error,
            },
        )

    return _rpc_error(message_id, -32601, f"Método no admitido: {method}")


@router.get("/mcp/{tenant_slug}")
@router.delete("/mcp/{tenant_slug}")
async def mcp_not_allowed(tenant_slug: str) -> Response:
    return Response(status_code=405, headers={"Allow": "POST"})
