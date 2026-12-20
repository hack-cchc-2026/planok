import asyncio

from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.tenant_user.repositories.find_tenant_user_repository import (
    FindTenantUserRepository,
)
from src.modules.tenant_user.repositories.save_tenant_user_repository import (
    SaveTenantUserRepository,
)
from src.modules.tenant_user.services.check_grantor_scope_helper import check_grantor_scope
from src.modules.tenant_user.services.tenant_user_messages import USER_NOT_FOUND_MESSAGE
from src.shared.helpers.auth.hash_password_helper import hash_password
from src.shared.helpers.tenant_user.build_tenant_user_schema_helper import (
    build_tenant_user_schema,
)
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.shared.schemas.tenant_user_schemas import (
    TenantUserSchema,
    UpdateTenantUserRequestSchema,
)


class UpdateTenantUserService:
    def __init__(
        self,
        find_tenant_user_repository: FindTenantUserRepository,
        save_tenant_user_repository: SaveTenantUserRepository,
    ):
        self.find_tenant_user_repository = find_tenant_user_repository
        self.save_tenant_user_repository = save_tenant_user_repository

    async def execute(
        self,
        tenant_id: str,
        user_id: str,
        request: UpdateTenantUserRequestSchema,
        grantor: TenantPrincipalSchema | None = None,
    ) -> TenantUserSchema:
        user = await self.find_tenant_user_repository.execute(tenant_id, user_id)
        if user is None:
            raise NotFoundException(USER_NOT_FOUND_MESSAGE)

        # Cambiar el propio nombre está permitido; desactivarse o cambiar la clave de otro, no.
        only_renames_self = (
            grantor is not None
            and user.id == grantor.user_id
            and request.is_active is None
            and request.password is None
            and "company" not in request.model_fields_set
        )
        if not only_renames_self:
            current_permissions = build_tenant_user_schema(user).permissions
            check_grantor_scope(grantor, user.id, current_permissions)

        if request.name is not None:
            user.name = request.name
        if "company" in request.model_fields_set:
            user.company = request.company
        if request.is_active is not None:
            user.is_active = request.is_active
        if request.password is not None:
            user.password_hash = await asyncio.to_thread(hash_password, request.password)

        user = await self.save_tenant_user_repository.execute(user)
        return build_tenant_user_schema(user)
