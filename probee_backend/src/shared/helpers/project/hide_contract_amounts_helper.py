from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.schemas.project_schema import ProjectSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


def can_see_amounts(principal: TenantPrincipalSchema) -> bool:
    """Precios, montos y estados de pago solo los ve quien tiene budget:read."""
    return principal.has_permission(Module.BUDGET, PermissionAction.READ)


def hide_contract_amounts(project: ProjectSchema) -> ProjectSchema:
    """Deja los datos del contrato sin montos (el valor de la UF). Los porcentajes se siguen viendo."""
    return project.model_copy(update={"contract": project.contract.model_copy(update={"uf_value": None})})


def contract_for(project: ProjectSchema, principal: TenantPrincipalSchema) -> ProjectSchema:
    return project if can_see_amounts(principal) else hide_contract_amounts(project)
