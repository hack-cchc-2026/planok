"""Ayuda de pruebas: traduce los headers de rol del MVP (X-Role, X-Name) a un usuario con permisos.

Permite que las pruebas de rutas escritas con roles sigan describiendo los mismos casos
(auditor registra, revisor aprueba, mandante solo lee) sobre el modelo de permisos por módulo.
"""

from fastapi import Header

from src.core.exceptions.unauthorized_exception import UnauthorizedException
from src.shared.constants.tenant_constants import DEMO_TENANT_ID
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

ROLE_PERMISSIONS: dict[str, dict[str, list[str]]] = {
    "auditor": {"plan": ["read"], "evidence": ["read", "write"], "dashboard": ["read"]},
    "revisor": {"plan": ["read"], "evidence": ["read"], "review": ["read", "approve"], "dashboard": ["read"], "report": ["read"]},
    "mandante": {"plan": ["read"], "dashboard": ["read"], "report": ["read"]},
}


def principal_for(role: str, name: str = "Persona", tenant_id: str = DEMO_TENANT_ID) -> TenantPrincipalSchema:
    permissions = ROLE_PERMISSIONS[role]
    return TenantPrincipalSchema(
        user_id=f"user-{role}",
        tenant_id=tenant_id,
        tenant_slug="demo",
        tenant_name="Demo",
        name=name,
        email=f"{role}@demo.probee.cl",
        enabled_modules=list(permissions),
        permissions=permissions,
    )


async def principal_from_role_headers(
    role: str | None = Header(default=None, alias="X-Role"),
    name: str | None = Header(default=None, alias="X-Name"),
) -> TenantPrincipalSchema:
    if role not in ROLE_PERMISSIONS or not name:
        raise UnauthorizedException("Ingresa para continuar")
    return principal_for(role, name)
