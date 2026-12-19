from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.tenant_user.repositories.find_tenant_user_repository import (
    FindTenantUserRepository,
)
from src.modules.tenant_user.repositories.replace_tenant_user_permissions_repository import (
    ReplaceTenantUserPermissionsRepository,
)
from src.modules.tenant_user.services.check_grantor_scope_helper import check_grantor_scope
from src.modules.tenant_user.services.tenant_user_messages import (
    INVALID_PERMISSIONS_MESSAGE,
    USER_NOT_FOUND_MESSAGE,
)
from src.shared.helpers.permissions.normalize_permissions_helper import (
    InvalidPermissionError,
    normalize_permissions,
)
from src.shared.helpers.tenant_user.build_tenant_user_schema_helper import (
    build_tenant_user_schema,
)
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.shared.schemas.tenant_user_schemas import TenantUserSchema


class ReplaceTenantUserPermissionsService:
    def __init__(
        self,
        find_tenant_user_repository: FindTenantUserRepository,
        replace_tenant_user_permissions_repository: ReplaceTenantUserPermissionsRepository,
    ):
        self.find_tenant_user_repository = find_tenant_user_repository
        self.replace_tenant_user_permissions_repository = replace_tenant_user_permissions_repository

    async def execute(
        self,
        tenant_id: str,
        user_id: str,
        permissions: dict[str, list[str]],
        grantor: TenantPrincipalSchema | None = None,
    ) -> TenantUserSchema:
        user = await self.find_tenant_user_repository.execute(tenant_id, user_id)
        if user is None:
            raise NotFoundException(USER_NOT_FOUND_MESSAGE)

        try:
            normalized = normalize_permissions(permissions)
        except InvalidPermissionError as error:
            raise BadRequestException(INVALID_PERMISSIONS_MESSAGE, "permissions") from error

        current_permissions = build_tenant_user_schema(user).permissions
        check_grantor_scope(grantor, user.id, current_permissions, normalized)

        user = await self.replace_tenant_user_permissions_repository.execute(user, normalized)
        return build_tenant_user_schema(user)
