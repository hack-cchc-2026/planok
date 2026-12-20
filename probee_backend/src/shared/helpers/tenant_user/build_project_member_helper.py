from collections.abc import Iterable
from datetime import datetime
from typing import Protocol

from src.shared.constants.permission_group_constants import PROJECT_SCOPED_MODULES
from src.shared.helpers.permissions.merge_permissions_helper import merge_permissions
from src.shared.helpers.permissions.resolve_effective_permissions_helper import resolve_effective_permissions
from src.shared.schemas.project_member_schemas import ProjectMemberSchema


class GrantLike(Protocol):
    project_id: str
    module: str
    action: str
    granted_by: str | None
    granted_at: datetime


class UserLike(Protocol):
    id: str
    name: str
    email: str
    company: str | None
    is_active: bool
    project_permissions: list

    def granted_permissions(self) -> list[tuple[str, str]]: ...


def build_project_member(user: UserLike, project_id: str, enabled_modules: Iterable[str]) -> ProjectMemberSchema | None:
    """La persona en el proyecto, o None si ahí no tiene ningún permiso de proyecto."""
    usable = set(enabled_modules) & {module.value for module in PROJECT_SCOPED_MODULES}
    organization = resolve_effective_permissions(user.granted_permissions(), usable)
    grants: list[GrantLike] = [grant for grant in user.project_permissions if grant.project_id == project_id]
    in_project = resolve_effective_permissions([(grant.module, grant.action) for grant in grants], usable)
    effective = merge_permissions(organization, in_project)
    if not effective:
        return None
    latest = max(grants, key=lambda grant: grant.granted_at, default=None)
    return ProjectMemberSchema(
        user_id=user.id,
        name=user.name,
        email=user.email,
        company=user.company,
        is_active=user.is_active,
        organization_permissions=organization,
        project_permissions=in_project,
        permissions=effective,
        granted_by=latest.granted_by if latest else None,
        granted_at=latest.granted_at if latest else None,
    )
