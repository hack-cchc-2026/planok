from datetime import datetime

from src.core.exceptions.bad_request_exception import BadRequestException
from src.core.exceptions.not_found_exception import NotFoundException
from src.modules.tenant_user.repositories.find_tenant_user_repository import FindTenantUserRepository
from src.modules.tenant_user.repositories.list_tenant_users_repository import ListTenantUsersRepository
from src.modules.tenant_user.repositories.replace_project_permissions_repository import (
    ReplaceProjectPermissionsRepository,
)
from src.modules.tenant_user.services.check_grantor_scope_helper import check_grantor_scope
from src.modules.tenant_user.services.tenant_user_messages import (
    INVALID_PERMISSIONS_MESSAGE,
    PROJECT_MODULES_ONLY_MESSAGE,
    USER_NOT_FOUND_MESSAGE,
)
from src.shared.constants.permission_group_constants import PROJECT_SCOPED_MODULES
from src.shared.helpers.permissions.normalize_permissions_helper import InvalidPermissionError, normalize_permissions
from src.shared.helpers.tenant_user.build_project_member_helper import build_project_member
from src.shared.schemas.project_member_schemas import ProjectMemberSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

MEMBER_NOT_FOUND_MESSAGE = "Esa persona no tiene permisos en este proyecto"


class ProjectMembersService:
    """Personas de un proyecto: quién trabaja ahí, de qué empresa y con qué permisos."""

    def __init__(
        self,
        list_tenant_users_repository: ListTenantUsersRepository,
        find_tenant_user_repository: FindTenantUserRepository,
        replace_project_permissions_repository: ReplaceProjectPermissionsRepository,
    ):
        self.list_tenant_users_repository = list_tenant_users_repository
        self.find_tenant_user_repository = find_tenant_user_repository
        self.replace_project_permissions_repository = replace_project_permissions_repository

    async def list_members(self, principal: TenantPrincipalSchema, project_id: str) -> list[ProjectMemberSchema]:
        users = await self.list_tenant_users_repository.execute(principal.tenant_id)
        members = (build_project_member(user, project_id, principal.enabled_modules) for user in users)
        return [member for member in members if member is not None]

    async def replace(
        self,
        principal: TenantPrincipalSchema,
        project_id: str,
        user_id: str,
        permissions: dict[str, list[str]],
        now: datetime,
    ) -> ProjectMemberSchema | None:
        user = await self.find_tenant_user_repository.execute(principal.tenant_id, user_id)
        if user is None:
            raise NotFoundException(USER_NOT_FOUND_MESSAGE)
        try:
            normalized = normalize_permissions(permissions)
        except InvalidPermissionError as error:
            raise BadRequestException(INVALID_PERMISSIONS_MESSAGE, "permissions") from error
        if any(module not in {item.value for item in PROJECT_SCOPED_MODULES} for module in normalized):
            raise BadRequestException(PROJECT_MODULES_ONLY_MESSAGE, "permissions")

        # Quien administra debe tener en este proyecto lo que la persona ya tiene ahí y lo que le da.
        current = build_project_member(user, project_id, principal.enabled_modules)
        check_grantor_scope(principal, user.id, current.project_permissions if current else {}, normalized)
        user = await self.replace_project_permissions_repository.execute(user, project_id, normalized, principal.name, now)
        return build_project_member(user, project_id, principal.enabled_modules)

    async def remove(self, principal: TenantPrincipalSchema, project_id: str, user_id: str, now: datetime) -> None:
        user = await self.find_tenant_user_repository.execute(principal.tenant_id, user_id)
        if user is None:
            raise NotFoundException(USER_NOT_FOUND_MESSAGE)
        if not any(grant.project_id == project_id for grant in user.project_permissions):
            raise NotFoundException(MEMBER_NOT_FOUND_MESSAGE)
        current = build_project_member(user, project_id, principal.enabled_modules)
        check_grantor_scope(principal, user.id, current.project_permissions if current else {})
        await self.replace_project_permissions_repository.execute(user, project_id, {}, principal.name, now)
