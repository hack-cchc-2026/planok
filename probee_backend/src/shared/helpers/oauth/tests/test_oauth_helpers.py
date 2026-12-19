import base64
import hashlib

import pytest

from src.shared.helpers.oauth.oauth_helpers import (
    append_query,
    grant_scopes,
    is_valid_redirect_uri,
    slug_from_resource,
    verify_pkce_s256,
)


class TestOAuthHelpers:
    @pytest.mark.unit
    def test_pkce_s256(self):
        verifier = "a" * 50
        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()

        assert verify_pkce_s256(verifier, challenge)
        assert not verify_pkce_s256("b" * 50, challenge)
        assert not verify_pkce_s256("short", challenge)

    @pytest.mark.unit
    @pytest.mark.parametrize(
        ("uri", "valid"),
        [
            ("https://claude.ai/api/mcp/auth_callback", True),
            ("http://localhost:33418/callback", True),
            ("http://127.0.0.1:5000/cb", True),
            ("http://evil.example/cb", False),
            ("https://ok.example/cb#frag", False),
            ("javascript:alert(1)", False),
        ],
    )
    def test_redirect_uri_rules(self, uri, valid):
        assert is_valid_redirect_uri(uri) is valid

    @pytest.mark.unit
    def test_scopes_are_limited_by_user_permissions(self):
        assert grant_scopes("probee:read probee:write", can_write=False) == "probee:read"
        assert grant_scopes(None, can_write=True) == "probee:read probee:write"
        assert grant_scopes("other", can_write=True) == "probee:read"

    @pytest.mark.unit
    def test_slug_from_resource(self):
        assert slug_from_resource("https://p.cl", "https://p.cl/mcp/demo") == "demo"
        assert slug_from_resource("https://p.cl", "https://p.cl/mcp/demo/x") is None
        assert slug_from_resource("https://p.cl", "https://otro.cl/mcp/demo") is None

    @pytest.mark.unit
    def test_append_query_keeps_existing_params(self):
        assert append_query("https://a.cl/cb?x=1", {"code": "c", "state": None}) == "https://a.cl/cb?x=1&code=c"
