from datetime import datetime

from pydantic import EmailStr, Field, field_validator

from src.shared.constants.auth_constants import MAX_EMAIL_LENGTH, MAX_USER_NAME_LENGTH
from src.shared.schemas.api_schema import ApiSchema
from src.shared.schemas.tenant_user_schemas import (
    validate_password_policy,
    validate_person_name,
)


class PlatformAdminSchema(ApiSchema):
    id: str
    name: str
    email: str
    is_active: bool
    created_at: datetime


class CreatePlatformAdminRequestSchema(ApiSchema):
    name: str = Field(min_length=1, max_length=MAX_USER_NAME_LENGTH)
    email: EmailStr = Field(max_length=MAX_EMAIL_LENGTH)
    password: str

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        return validate_person_name(value)

    @field_validator("email")
    @classmethod
    def lower_email(cls, value: str) -> str:
        return value.lower()

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str) -> str:
        return validate_password_policy(value)


class UpdatePlatformAdminRequestSchema(ApiSchema):
    name: str | None = Field(default=None, min_length=1, max_length=MAX_USER_NAME_LENGTH)
    is_active: bool | None = None
    password: str | None = None

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str | None) -> str | None:
        return None if value is None else validate_person_name(value)

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str | None) -> str | None:
        return None if value is None else validate_password_policy(value)
