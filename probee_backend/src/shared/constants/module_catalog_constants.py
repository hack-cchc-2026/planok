from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction

# Catálogo de módulos con sus acciones permitidas. Los textos son los que ve la persona.
MODULE_CATALOG: dict[Module, dict] = {
    Module.PLAN: {
        "label": "Plano",
        "description": "Plano, recintos, partidas, planos y documentos de la obra.",
        "actions": {
            PermissionAction.READ: "Ver el plano, las partidas y los documentos",
            PermissionAction.WRITE: "Subir planos y documentos",
            PermissionAction.APPROVE: "Aprobar el plan y restablecer los datos de ejemplo",
        },
    },
    Module.EVIDENCE: {
        "label": "Auditar",
        "description": "Registro de evidencias con fotos.",
        "actions": {
            PermissionAction.READ: "Ver evidencias",
            PermissionAction.WRITE: "Registrar y corregir evidencias, subir fotos, videos y audios",
        },
    },
    Module.REVIEW: {
        "label": "Revisión",
        "description": "Revisión de evidencias dudosas.",
        "actions": {
            PermissionAction.READ: "Ver evidencias por revisar",
            PermissionAction.APPROVE: "Confirmar o rechazar evidencias",
        },
    },
    Module.DASHBOARD: {
        "label": "Panel",
        "description": "Avance real, avance del plan y desviación.",
        "actions": {PermissionAction.READ: "Ver el panel"},
    },
    Module.REPORT: {
        "label": "Informe",
        "description": "Informe imprimible del avance.",
        "actions": {PermissionAction.READ: "Ver e imprimir el informe"},
    },
    Module.USERS: {
        "label": "Usuarios",
        "description": "Usuarios y permisos de la organización.",
        "actions": {
            PermissionAction.READ: "Ver usuarios y permisos",
            PermissionAction.WRITE: "Crear usuarios, cambiar sus datos y permisos",
        },
    },
    Module.ASSISTANT: {
        "label": "Asistente",
        "description": "Asistente conversacional que opera el sistema con los permisos del usuario.",
        "actions": {
            PermissionAction.READ: "Conversar y consultar con el asistente",
            PermissionAction.WRITE: "Pedir al asistente que registre o cambie datos",
        },
    },
    Module.MCP: {
        "label": "Conexión de agentes (MCP)",
        "description": "Conexión de agentes externos por MCP con inicio de sesión OAuth.",
        "actions": {
            PermissionAction.READ: "Conectar un agente externo para consultar",
            PermissionAction.WRITE: "Permitir que el agente externo registre o cambie datos",
        },
    },
    Module.BUDGET: {
        "label": "Presupuesto y pagos",
        "description": "Precios, montos y estados de pago de cada proyecto. Sin este permiso se ven avances y pesos, nunca montos.",
        "actions": {
            PermissionAction.READ: "Ver precios, montos y estados de pago",
            PermissionAction.WRITE: "Preparar y enviar estados de pago, y elegir el modo de pago",
            PermissionAction.APPROVE: "Aprobar u observar estados de pago (mandante)",
        },
    },
}

ALL_MODULES: list[str] = [module.value for module in Module]
