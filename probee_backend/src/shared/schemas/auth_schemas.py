from pydantic import EmailStr, Field, field_validator

from src.shared.constants.auth_constants import MAX_EMAIL_LENGTH, MAX_PASSWORD_BYTES
from src.shared.constants.tenant_constants import MAX_SLUG_LENGTH
from src.shared.schemas.api_schema import ApiSchema


class LoginRequestSchema(ApiSchema):
    tenant_slug: str = Field(min_length=1, max_length=MAX_SLUG_LENGTH)
    email: EmailStr = Field(max_length=MAX_EMAIL_LENGTH)
    password: str = Field(min_length=1, max_length=MAX_PASSWORD_BYTES)

    @field_validator("tenant_slug")
    @classmethod
    def normalize_slug(cls, value: str) -> str:
        return value.strip().lower()


class PlatformLoginRequestSchema(ApiSchema):
    email: EmailStr = Field(max_length=MAX_EMAIL_LENGTH)
    password: str = Field(min_length=1, max_length=MAX_PASSWORD_BYTES)


class TenantSummarySchema(ApiSchema):
    id: str
    slug: str
    name: str


class TenantUserProfileSchema(ApiSchema):
    id: str
    name: str
    email: str
    company: str | None = None
    tenant: TenantSummarySchema
    enabled_modules: list[str]
    # Los de la organización: valen en todos los proyectos.
    permissions: dict[str, list[str]]
    # Los que se suman en cada proyecto, por id de proyecto.
    project_permissions: dict[str, dict[str, list[str]]] = {}


class TenantLoginResponseSchema(ApiSchema):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: TenantUserProfileSchema


class PlatformAdminProfileSchema(ApiSchema):
    id: str
    name: str
    email: str


class PlatformLoginResponseSchema(ApiSchema):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    admin: PlatformAdminProfileSchema
