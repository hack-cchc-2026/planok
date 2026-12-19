from fastapi import Header

from src.core.exceptions.unauthorized_exception import UnauthorizedException
from src.shared.constants.actor_constants import (
    MAX_ACTOR_NAME_LENGTH,
    NAME_HEADER,
    ROLE_HEADER,
)
from src.shared.enums.role_enum import Role
from src.shared.schemas.actor_schema import ActorSchema


async def get_current_actor(
    role_header: str | None = Header(default=None, alias=ROLE_HEADER),
    name_header: str | None = Header(default=None, alias=NAME_HEADER),
) -> ActorSchema:
    valid_roles = {role.value for role in Role}

    if role_header not in valid_roles:
        raise UnauthorizedException("Elige un rol para continuar")

    name = (name_header or "").strip()

    if not name or len(name) > MAX_ACTOR_NAME_LENGTH:
        raise UnauthorizedException("Escribe tu nombre para continuar")

    return ActorSchema(role=Role(role_header), name=name)
