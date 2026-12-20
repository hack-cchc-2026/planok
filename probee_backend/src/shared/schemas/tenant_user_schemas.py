from datetime import datetime

from pydantic import EmailStr, Field, field_validator

from src.shared.constants.auth_constants import (
    MAX_COMPANY_LENGTH,
    MAX_EMAIL_LENGTH,
    MAX_PASSWORD_BYTES,
    MAX_USER_NAME_LENGTH,
    MIN_PASSWORD_LENGTH,
)
from src.shared.schemas.api_schema import ApiSchema


def validate_password_policy(value: str) -> str:
    if len(value) < MIN_PASSWORD_LENGTH or len(value.encode("utf-8")) > MAX_PASSWORD_BYTES:
        raise ValueError("invalid password length")
    return value


def validate_person_name(value: str) -> str:
    name = value.strip()
    if not name:
        raise ValueError("empty name")
    return name


def clean_company(value: str | None) -> str | None:
    """Empresa opcional: un texto vacío la borra."""
    if value is None:
        return None
    return value.strip() or None


class TenantUserSchema(ApiSchema):
    id: str
    name: str
    email: str
    company: str | None = None
    is_active: bool
    created_at: datetime
    # Los de la organización (valen en todos los proyectos) y los que se suman en cada proyecto.
    permissions: dict[str, list[str]]
    project_permissions: dict[str, dict[str, list[str]]] = Field(default_factory=dict)


class CreateTenantUserRequestSchema(ApiSchema):
    name: str = Field(min_length=1, max_length=MAX_USER_NAME_LENGTH)
    email: EmailStr = Field(max_length=MAX_EMAIL_LENGTH)
    company: str | None = Field(default=None, max_length=MAX_COMPANY_LENGTH)
    password: str
    permissions: dict[str, list[str]] = Field(default_factory=dict)

    @field_validator("company")
    @classmethod
    def strip_company(cls, value: str | None) -> str | None:
        return clean_company(value)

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


class UpdateTenantUserRequestSchema(ApiSchema):
    name: str | None = Field(default=None, min_length=1, max_length=MAX_USER_NAME_LENGTH)
    # Solo cambia si viene en la petición; null o "" la borra.
    company: str | None = Field(default=None, max_length=MAX_COMPANY_LENGTH)
    is_active: bool | None = None
    password: str | None = None

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str | None) -> str | None:
        return None if value is None else validate_person_name(value)

    @field_validator("company")
    @classmethod
    def strip_company(cls, value: str | None) -> str | None:
        return clean_company(value)

    @field_validator("password")
    @classmethod
    def check_password(cls, value: str | None) -> str | None:
        return None if value is None else validate_password_policy(value)


class ReplacePermissionsRequestSchema(ApiSchema):
    permissions: dict[str, list[str]]
