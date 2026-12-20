import json
import logging
from dataclasses import replace

from src.modules.activity.services.record_activity_service import record_activity
from src.modules.agent_tools.services.tool_registry import (
    DOMAIN_ERRORS,
    TOOLS_BY_NAME,
    ToolContext,
    ToolError,
    parse_tool_input,
    resolve_default_tool_project,
)
from src.shared.constants.project_constants import PROJECT_NOT_FOUND_MESSAGE
from src.shared.enums.activity_channel_enum import ActivityChannel
from src.shared.enums.activity_status_enum import ActivityStatus
from src.shared.schemas.activity_schemas import ActivityEntrySchema

logger = logging.getLogger(__name__)


class ToolResult:
    def __init__(self, data: dict, is_error: bool = False):
        self.data = data
        self.is_error = is_error

    def as_text(self) -> str:
        return json.dumps(self.data, ensure_ascii=False, default=str)


async def execute_tool(
    name: str,
    raw_input: dict,
    context: ToolContext,
    channel: ActivityChannel,
    allow_write: bool,
) -> ToolResult:
    """Valida, comprueba permisos, ejecuta y registra en la actividad del usuario."""
    tool = TOOLS_BY_NAME.get(name)
    status = ActivityStatus.SUCCESS
    try:
        if tool is None:
            raise ToolError(f"La herramienta {name} no existe")
        if not tool.is_offered_to(context.principal) or (tool.is_write and not allow_write):
            status = ActivityStatus.DENIED
            raise ToolError("No tienes permiso para esta acción")
        args = parse_tool_input(tool, raw_input)
        if tool.takes_project:
            # Valen los permisos de la organización más los del proyecto de la herramienta.
            project_id = args.project_id or (await resolve_default_tool_project(context)).id
            # Sin ningún permiso en el proyecto, el proyecto no existe para la persona (como el 404 de la web).
            if not context.principal.can_see_project(project_id):
                raise ToolError(f"{PROJECT_NOT_FOUND_MESSAGE}: {project_id}")
            context = replace(context, principal=context.principal.for_project(project_id))
            if not tool.is_allowed_for(context.principal):
                status = ActivityStatus.DENIED
                raise ToolError("No tienes permiso para esta acción en este proyecto")
        result = ToolResult(await tool.handler(context, args))
    except ToolError as error:
        status = status if status == ActivityStatus.DENIED else ActivityStatus.ERROR
        result = ToolResult({"error": error.message}, is_error=True)
    except DOMAIN_ERRORS as error:
        status = ActivityStatus.ERROR
        result = ToolResult({"error": error.message}, is_error=True)
    except Exception as error:
        logger.exception("Tool failed: tool=%s error_type=%s", name, type(error).__name__)
        await context.session.rollback()
        status = ActivityStatus.ERROR
        result = ToolResult({"error": "Ocurrió un error inesperado al ejecutar la acción"}, is_error=True)

    principal = context.principal
    await record_activity(
        ActivityEntrySchema(
            tenant_id=principal.tenant_id,
            user_id=principal.user_id,
            user_name=principal.name,
            user_email=principal.email,
            channel=channel,
            action=f"tool.{name}"[:80],
            module=tool.module if tool else None,
            summary=f"{'Asistente' if channel == ActivityChannel.ASSISTANT else 'Agente MCP'}: {tool.title if tool else name}",
            status=status,
            details={"input": raw_input, "error": result.data.get("error") if result.is_error else None},
        )
    )
    return result
