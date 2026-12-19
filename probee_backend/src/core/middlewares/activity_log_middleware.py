from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from src.core.config import settings
from src.modules.activity.services.record_activity_service import record_activity
from src.shared.enums.activity_channel_enum import ActivityChannel
from src.shared.enums.activity_status_enum import ActivityStatus
from src.shared.helpers.activity.describe_web_action_helper import describe_web_action
from src.shared.schemas.activity_schemas import ActivityEntrySchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

READ_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})
# El asistente registra cada mensaje y cada herramienta por su cuenta.
SELF_LOGGED_PREFIXES = ("/assistant",)


def _status_for(code: int) -> ActivityStatus:
    if code < 400:
        return ActivityStatus.SUCCESS
    if code in (401, 403):
        return ActivityStatus.DENIED
    return ActivityStatus.ERROR


class ActivityLogMiddleware(BaseHTTPMiddleware):
    """Registra cada acción que cambia datos hecha por un usuario de organización en la web."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        response = await call_next(request)

        principal: TenantPrincipalSchema | None = getattr(request.state, "tenant_principal", None)
        route = request.scope.get("route")
        if principal is None or request.method in READ_METHODS or route is None:
            return response

        route_path = getattr(route, "path", "").removeprefix(settings.api_prefix)
        if route_path.startswith(SELF_LOGGED_PREFIXES):
            return response

        summary, module = describe_web_action(request.method, route_path)
        await record_activity(
            ActivityEntrySchema(
                tenant_id=principal.tenant_id,
                user_id=principal.user_id,
                user_name=principal.name,
                user_email=principal.email,
                channel=ActivityChannel.WEB,
                action=f"{request.method} {route_path}",
                module=module,
                summary=summary,
                status=_status_for(response.status_code),
                details={"path": request.url.path, "statusCode": response.status_code, **request.path_params},
            )
        )
        return response
