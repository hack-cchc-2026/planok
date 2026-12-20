# Texto que ve la persona para cada acción web registrada (método y plantilla de ruta).
WEB_ACTIONS: dict[tuple[str, str], tuple[str, str | None]] = {
    ("POST", "/projects"): ("Creó un proyecto", "plan"),
    ("PATCH", "/projects/{project_id}"): ("Cambió un proyecto", "plan"),
    ("POST", "/projects/{project_id}/evidences"): ("Registró una evidencia", "evidence"),
    ("PATCH", "/projects/{project_id}/evidences/{evidence_id}"): ("Revisó una evidencia", "review"),
    ("POST", "/evidences"): ("Registró una evidencia", "evidence"),
    ("PATCH", "/evidences/{evidence_id}"): ("Revisó una evidencia", "review"),
    ("POST", "/documents"): ("Subió un documento", "plan"),
    ("POST", "/projects/{project_id}/payment-statements"): ("Preparó un estado de pago", "budget"),
    ("POST", "/projects/{project_id}/payment-statements/{number}/recalculate"): ("Recalculó un estado de pago", "budget"),
    ("PATCH", "/projects/{project_id}/payment-statements/{number}/lines/{work_item_id}"): (
        "Cambió el avance declarado de un estado de pago",
        "budget",
    ),
    ("POST", "/projects/{project_id}/payment-statements/{number}/submit"): ("Envió un estado de pago", "budget"),
    ("POST", "/projects/{project_id}/payment-statements/{number}/approve"): ("Aprobó un estado de pago", "budget"),
    ("POST", "/projects/{project_id}/payment-statements/{number}/observe"): ("Observó un estado de pago", "budget"),
    ("POST", "/projects/{project_id}/criteria-proposals"): ("Propuso criterios de revisión", "plan"),
    ("POST", "/projects/{project_id}/criteria-proposals/accept"): ("Aceptó criterios de revisión", "plan"),
    ("POST", "/projects/{project_id}/criteria-proposals/discard"): ("Descartó criterios de revisión", "plan"),
    ("PATCH", "/projects/{project_id}/criteria-proposals/{proposal_id}"): ("Editó un criterio propuesto", "plan"),
    ("POST", "/users"): ("Creó un usuario", "users"),
    ("PATCH", "/users/{user_id}"): ("Cambió un usuario", "users"),
    ("PUT", "/users/{user_id}/permissions"): ("Cambió permisos de un usuario", "users"),
    ("PUT", "/users/{user_id}/projects/{project_id}/permissions"): ("Cambió los permisos de una persona en un proyecto", "users"),
    ("DELETE", "/projects/{project_id}/members/{user_id}"): ("Quitó a una persona de un proyecto", "users"),
    ("POST", "/seed/reset"): ("Restableció los datos de ejemplo", "plan"),
    ("DELETE", "/mcp/connections/{client_id}"): ("Desconectó un agente MCP", "mcp"),
}


def describe_web_action(method: str, route_path: str) -> tuple[str, str | None]:
    return WEB_ACTIONS.get((method, route_path), (f"{method} {route_path}", None))
