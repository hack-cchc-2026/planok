from collections.abc import Awaitable, Callable

from fastapi import Depends

from src.core.exceptions.forbidden_exception import ForbiddenException
from src.core.guards.get_current_actor_guard import get_current_actor
from src.shared.enums.role_enum import Role
from src.shared.schemas.actor_schema import ActorSchema


def require_roles(*allowed_roles: Role) -> Callable[..., Awaitable[ActorSchema]]:
    async def check_actor_role(
        actor: ActorSchema = Depends(get_current_actor),
    ) -> ActorSchema:
        if actor.role not in allowed_roles:
            raise ForbiddenException()

        return actor

    return check_actor_role
