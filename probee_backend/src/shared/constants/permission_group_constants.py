from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction

# Lecturas del proyecto y de las evidencias: las usan el plano, el panel, la revisión y el informe.
PROJECT_VIEW_PERMISSIONS: tuple[tuple[Module, PermissionAction], ...] = (
    (Module.PLAN, PermissionAction.READ),
    (Module.EVIDENCE, PermissionAction.READ),
    (Module.REVIEW, PermissionAction.READ),
    (Module.DASHBOARD, PermissionAction.READ),
    (Module.REPORT, PermissionAction.READ),
)

DASHBOARD_VIEW_PERMISSIONS: tuple[tuple[Module, PermissionAction], ...] = (
    (Module.DASHBOARD, PermissionAction.READ),
    (Module.REPORT, PermissionAction.READ),
)

# Módulos que se pueden otorgar en un proyecto específico, además de los de la organización. Usuarios,
# asistente y MCP son de la organización: el asistente y MCP ya respetan los permisos de cada proyecto.
PROJECT_SCOPED_MODULES: tuple[Module, ...] = (
    Module.PLAN,
    Module.EVIDENCE,
    Module.REVIEW,
    Module.DASHBOARD,
    Module.REPORT,
    Module.BUDGET,
)
