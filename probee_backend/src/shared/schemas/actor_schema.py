from pydantic import BaseModel

from src.shared.enums.role_enum import Role


class ActorSchema(BaseModel):
    role: Role
    name: str
