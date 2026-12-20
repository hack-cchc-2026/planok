from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from src.core.config import settings
from src.core.exceptions.unauthorized_exception import UnauthorizedException
from src.modules.auth.services.authenticate_tenant_user_service import (
    AuthenticateTenantUserService,
)
from src.shared.constants.auth_constants import PLATFORM_TOKEN_AUDIENCE, TENANT_TOKEN_AUDIENCE
from src.shared.helpers.auth.create_access_token_helper import create_access_token


def build_user(is_active: bool = True, tenant_is_active: bool = True) -> SimpleNamespace:
    tenant = SimpleNamespace(
        id="t1",
        slug="demo",
        name="Demo",
        is_active=tenant_is_active,
        enabled_modules=["plan", "dashboard"],
    )
    return SimpleNamespace(
        id="u1",
        tenant_id="t1",
        tenant=tenant,
        name="Dani",
        email="dani@demo.probee.cl",
        company="Constructora Andes",
        is_active=is_active,
        granted_permissions=lambda: [("plan", "read"), ("review", "approve")],
        granted_project_permissions=lambda: {
            "p2": [("dashboard", "read"), ("users", "read"), ("review", "read")],
            "p3": [("report", "read")],
        },
    )


def build_token(audience: str = TENANT_TOKEN_AUDIENCE, minutes: int = 5) -> str:
    return create_access_token(
        subject="u1",
        audience=audience,
        secret=settings.jwt_secret,
        now=datetime.now(timezone.utc),
        expires_in=timedelta(minutes=minutes),
        extra_claims={"tid": "t1"},
    )


def build_service(user) -> tuple[AuthenticateTenantUserService, AsyncMock]:
    repository = AsyncMock()
    repository.execute.return_value = user
    return AuthenticateTenantUserService(repository), repository


class TestAuthenticateTenantUserService:
    @pytest.mark.unit
    async def test_valid_token_returns_effective_permissions_of_enabled_modules(self):
        service, repository = build_service(build_user())

        principal = await service.execute(build_token())

        repository.execute.assert_awaited_once_with("t1", "u1")
        assert principal.tenant_slug == "demo"
        assert principal.permissions == {"plan": ["read"]}
        assert principal.company == "Constructora Andes"
        # En cada proyecto solo cuentan los módulos de proyecto habilitados en la organización.
        assert principal.project_permissions == {"p2": {"dashboard": ["read"]}}

    @pytest.mark.unit
    async def test_missing_token_is_unauthorized(self):
        service, _ = build_service(build_user())

        with pytest.raises(UnauthorizedException):
            await service.execute(None)

    @pytest.mark.unit
    async def test_platform_token_is_rejected(self):
        service, repository = build_service(build_user())

        with pytest.raises(UnauthorizedException):
            await service.execute(build_token(audience=PLATFORM_TOKEN_AUDIENCE))
        repository.execute.assert_not_awaited()

    @pytest.mark.unit
    async def test_expired_token_is_rejected(self):
        service, _ = build_service(build_user())

        with pytest.raises(UnauthorizedException):
            await service.execute(build_token(minutes=-1))

    @pytest.mark.unit
    @pytest.mark.parametrize(
        "user",
        [None, build_user(is_active=False), build_user(tenant_is_active=False)],
    )
    async def test_missing_or_inactive_user_or_tenant_is_rejected(self, user):
        service, _ = build_service(user)

        with pytest.raises(UnauthorizedException):
            await service.execute(build_token())
