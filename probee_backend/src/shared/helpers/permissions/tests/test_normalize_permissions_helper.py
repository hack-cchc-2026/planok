import pytest

from src.shared.helpers.permissions.normalize_permissions_helper import (
    InvalidPermissionError,
    normalize_permissions,
)


class TestNormalizePermissions:
    @pytest.mark.unit
    def test_adds_read_and_orders_modules_and_actions(self):
        permissions = normalize_permissions({"review": ["approve"], "plan": ["write", "write"]})

        assert permissions == {"plan": ["read", "write"], "review": ["read", "approve"]}

    @pytest.mark.unit
    def test_drops_modules_without_actions(self):
        assert normalize_permissions({"plan": []}) == {}

    @pytest.mark.unit
    @pytest.mark.parametrize(
        "permissions",
        [{"unknown": ["read"]}, {"plan": ["delete"]}, {"dashboard": ["write"]}],
    )
    def test_rejects_unknown_or_not_applicable_permissions(self, permissions):
        with pytest.raises(InvalidPermissionError):
            normalize_permissions(permissions)
