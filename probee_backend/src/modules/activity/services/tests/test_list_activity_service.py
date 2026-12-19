from unittest.mock import AsyncMock

import pytest

from src.modules.activity.services.list_activity_service import ListActivityService
from src.shared.schemas.tenant_principal_schema import TenantPrincipalSchema


def build_viewer(permissions: dict[str, list[str]]) -> TenantPrincipalSchema:
    return TenantPrincipalSchema(
        user_id="me",
        tenant_id="t1",
        tenant_slug="demo",
        tenant_name="Demo",
        name="Yo",
        email="yo@demo.cl",
        enabled_modules=list(permissions),
        permissions=permissions,
    )


class TestListActivityService:
    @pytest.mark.unit
    async def test_user_without_users_read_only_sees_own_activity(self):
        repository = AsyncMock()
        repository.execute.return_value = []

        await ListActivityService(repository).execute("t1", "other", None, None, 50, build_viewer({"plan": ["read"]}))

        repository.execute.assert_awaited_once_with("t1", "me", None, None, 50)

    @pytest.mark.unit
    async def test_user_with_users_read_can_filter_by_any_user(self):
        repository = AsyncMock()
        repository.execute.return_value = []

        await ListActivityService(repository).execute("t1", "other", "mcp", 10, 999, build_viewer({"users": ["read"]}))

        repository.execute.assert_awaited_once_with("t1", "other", "mcp", 10, 200)
