from src.core.config import settings
from src.core.exceptions.unauthorized_exception import UnauthorizedException
from src.modules.tenant_user.repositories.find_tenant_user_repository import (
    FindTenantUserRepository,
)
from src.shared.constants.auth_constants import SESSION_EXPIRED_MESSAGE, TENANT_TOKEN_AUDIENCE
from src.shared.helpers.auth.decode_access_token_helper import decode_access_token
from src.shared.helpers.tenant_user.build_tenant_principal_helper import (
    build_tenant_principal,
)
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


class AuthenticateTenantUserService:
    """Valida el token y vuelve a leer usuario, organización y permisos en cada solicitud,
    para que desactivar a alguien o quitarle un permiso tenga efecto inmediato."""

    def __init__(self, find_tenant_user_repository: FindTenantUserRepository):
        self.find_tenant_user_repository = find_tenant_user_repository

    async def execute(
        self,
        token: str | None,
        audience: str = TENANT_TOKEN_AUDIENCE,
    ) -> TenantPrincipalSchema:
        if not token:
            raise UnauthorizedException("Ingresa para continuar")

        claims = decode_access_token(token, audience, settings.jwt_secret)
        tenant_id = claims.get("tid") if claims else None
        if claims is None or not isinstance(tenant_id, str):
            raise UnauthorizedException(SESSION_EXPIRED_MESSAGE)

        user = await self.find_tenant_user_repository.execute(tenant_id, claims["sub"])
        if user is None or not user.is_active or not user.tenant.is_active:
            raise UnauthorizedException(SESSION_EXPIRED_MESSAGE)

        return build_tenant_principal(user)
