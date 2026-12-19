from datetime import datetime

from pydantic import Field, field_validator

from src.shared.constants.module_catalog_constants import ALL_MODULES
from src.shared.constants.tenant_constants import (
    MAX_SLUG_LENGTH,
    MAX_TENANT_NAME_LENGTH,
    RESERVED_SLUGS,
    SLUG_PATTERN,
)
from src.shared.enums.module_enum import Module
from src.shared.schemas.api_schema import ApiSchema


def _validate_slug(value: str) -> str:
    slug = value.strip().lower()
    if not SLUG_PATTERN.fullmatch(slug) or slug in RESERVED_SLUGS:
        raise ValueError("invalid slug")
    return slug


def _validate_modules(value: list[Module]) -> list[str]:
    selected = {module.value for module in value}
    return [module for module in ALL_MODULES if module in selected]


class TenantSchema(ApiSchema):
    id: str
    slug: str
    name: str
    is_active: bool
    enabled_modules: list[str]
    created_at: datetime
    user_count: int = 0
    assistant_instructions: str = ""
    mcp_url: str = ""


class CreateTenantRequestSchema(ApiSchema):
    slug: str = Field(min_length=1, max_length=MAX_SLUG_LENGTH)
    name: str = Field(min_length=1, max_length=MAX_TENANT_NAME_LENGTH)
    enabled_modules: list[Module] = Field(default_factory=lambda: list(Module))
    load_demo_data: bool = False

    @field_validator("slug")
    @classmethod
    def normalize_slug(cls, value: str) -> str:
        return _validate_slug(value)

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str) -> str:
        name = value.strip()
        if not name:
            raise ValueError("empty name")
        return name

    @field_validator("enabled_modules")
    @classmethod
    def order_modules(cls, value: list[Module]) -> list[str]:
        return _validate_modules(value)


class UpdateTenantRequestSchema(ApiSchema):
    name: str | None = Field(default=None, min_length=1, max_length=MAX_TENANT_NAME_LENGTH)
    is_active: bool | None = None
    enabled_modules: list[Module] | None = None
    assistant_instructions: str | None = Field(default=None, max_length=4000)

    @field_validator("name")
    @classmethod
    def strip_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        name = value.strip()
        if not name:
            raise ValueError("empty name")
        return name

    @field_validator("enabled_modules")
    @classmethod
    def order_modules(cls, value: list[Module] | None) -> list[str] | None:
        return None if value is None else _validate_modules(value)


class ModuleActionSchema(ApiSchema):
    action: str
    label: str


class ModuleCatalogItemSchema(ApiSchema):
    module: str
    label: str
    description: str
    actions: list[ModuleActionSchema]
