import asyncio
from datetime import datetime
from uuid import uuid4

from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.tenant.repositories.find_tenant_repository import FindTenantRepository
from src.modules.tenant.services.get_tenant_service import TENANT_NOT_FOUND_MESSAGE
from src.modules.tenant_user.models.tenant_user_model import TenantUser
from src.modules.tenant_user.models.tenant_user_permission_model import (
    TenantUserPermission,
)
from src.modules.tenant_user.repositories.find_tenant_user_by_email_repository import (
    FindTenantUserByEmailRepository,
)
from src.modules.tenant_user.repositories.save_tenant_user_repository import (
    SaveTenantUserRepository,
)
from src.modules.tenant_user.services.check_grantor_scope_helper import check_grantor_scope
from src.modules.tenant_user.services.tenant_user_messages import (
    DUPLICATE_EMAIL_MESSAGE,
    INVALID_PERMISSIONS_MESSAGE,
)
from src.shared.helpers.auth.hash_password_helper import hash_password
from src.shared.helpers.permissions.normalize_permissions_helper import (
    InvalidPermissionError,
    normalize_permissions,
)
from src.shared.helpers.tenant_user.build_tenant_user_schema_helper import (
    build_tenant_user_schema,
)
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema
from src.shared.schemas.tenant_user_schemas import (
    CreateTenantUserRequestSchema,
    TenantUserSchema,
)


class CreateTenantUserService:
    def __init__(
        self,
        find_tenant_repository: FindTenantRepository,
        find_tenant_user_by_email_repository: FindTenantUserByEmailRepository,
        save_tenant_user_repository: SaveTenantUserRepository,
    ):
        self.find_tenant_repository = find_tenant_repository
        self.find_tenant_user_by_email_repository = find_tenant_user_by_email_repository
        self.save_tenant_user_repository = save_tenant_user_repository

    async def execute(
        self,
        tenant_id: str,
        request: CreateTenantUserRequestSchema,
        now: datetime,
        grantor: TenantPrincipalSchema | None = None,
    ) -> TenantUserSchema:
        tenant = await self.find_tenant_repository.execute(tenant_id)
        if tenant is None:
            raise NotFoundException(TENANT_NOT_FOUND_MESSAGE)

        try:
            permissions = normalize_permissions(request.permissions)
        except InvalidPermissionError as error:
            raise BadRequestException(INVALID_PERMISSIONS_MESSAGE, "permissions") from error

        check_grantor_scope(grantor, None, {}, permissions)

        existing = await self.find_tenant_user_by_email_repository.execute(tenant_id, request.email)
        if existing is not None:
            raise ConflictException(DUPLICATE_EMAIL_MESSAGE, "email")

        password_hash = await asyncio.to_thread(hash_password, request.password)
        user = await self.save_tenant_user_repository.execute(
            TenantUser(
                id=str(uuid4()),
                tenant_id=tenant_id,
                email=request.email,
                name=request.name,
                company=request.company,
                password_hash=password_hash,
                is_active=True,
                created_at=now,
                permissions=[
                    TenantUserPermission(module=module, action=action)
                    for module, actions in permissions.items()
                    for action in actions
                ],
            )
        )
        return build_tenant_user_schema(user)
