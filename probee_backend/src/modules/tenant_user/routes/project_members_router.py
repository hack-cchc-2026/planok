from fastapi import APIRouter, Depends, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.database import get_session
from src.core.guards.require_project_permission_guard import require_project_permission
from src.modules.tenant_user.repositories.find_tenant_user_repository import FindTenantUserRepository
from src.modules.tenant_user.repositories.list_tenant_users_repository import ListTenantUsersRepository
from src.modules.tenant_user.repositories.replace_project_permissions_repository import (
    ReplaceProjectPermissionsRepository,
)
from src.modules.tenant_user.services.project_members_service import ProjectMembersService
from src.shared.enums.module_enum import Module
from src.shared.enums.permission_action_enum import PermissionAction
from src.shared.helpers.evidence.get_utc_now_helper import get_utc_now
from src.shared.schemas.project_member_schemas import ProjectMemberSchema, ReplaceProjectPermissionsRequestSchema
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema

router = APIRouter(tags=["users"])
BASE = "/projects/{project_id}/members"


def build_service(session: AsyncSession) -> ProjectMembersService:
    return ProjectMembersService(
        ListTenantUsersRepository(session),
        FindTenantUserRepository(session),
        ReplaceProjectPermissionsRepository(session),
    )


@router.get(BASE, response_model=list[ProjectMemberSchema], status_code=status.HTTP_200_OK)
async def list_project_members(
    project_id: str,
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.USERS, PermissionAction.READ)),
    session: AsyncSession = Depends(get_session),
) -> list[ProjectMemberSchema]:
    return await build_service(session).list_members(principal, project_id)


@router.put(
    "/users/{user_id}/projects/{project_id}/permissions",
    response_model=ProjectMemberSchema | None,
    status_code=status.HTTP_200_OK,
)
async def replace_project_member(
    user_id: str,
    project_id: str,
    request: ReplaceProjectPermissionsRequestSchema,
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.USERS, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> ProjectMemberSchema | None:
    """Agrega a una persona al proyecto o cambia sus permisos ahí. Sin permisos, la quita (responde null)."""
    return await build_service(session).replace(principal, project_id, user_id, request.permissions, get_utc_now())


@router.delete(f"{BASE}/{{user_id}}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_project_member(
    project_id: str,
    user_id: str,
    principal: TenantPrincipalSchema = Depends(require_project_permission(Module.USERS, PermissionAction.WRITE)),
    session: AsyncSession = Depends(get_session),
) -> Response:
    await build_service(session).remove(principal, project_id, user_id, get_utc_now())
    return Response(status_code=status.HTTP_204_NO_CONTENT)
