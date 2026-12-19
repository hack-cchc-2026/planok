import base64
import hashlib
import hmac
import secrets
from urllib.parse import urlencode, urlparse, urlunparse

from src.shared.constants.oauth_constants import SCOPE_READ, SCOPE_WRITE, SUPPORTED_SCOPES

LOOPBACK_HOSTS = frozenset({"localhost", "127.0.0.1", "[::1]", "::1"})


def hash_secret(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def new_secret() -> str:
    return secrets.token_urlsafe(32)


def verify_pkce_s256(code_verifier: str, code_challenge: str) -> bool:
    if not 43 <= len(code_verifier) <= 128:
        return False
    digest = hashlib.sha256(code_verifier.encode("ascii", errors="ignore")).digest()
    expected = base64.urlsafe_b64encode(digest).rstrip(b"=").decode()
    return hmac.compare_digest(expected, code_challenge)


def is_valid_redirect_uri(uri: str) -> bool:
    """HTTPS o localhost (RFC 8252 para apps nativas). Sin fragmento."""
    try:
        parsed = urlparse(uri)
    except ValueError:
        return False
    if parsed.fragment or not parsed.netloc:
        return False
    if parsed.scheme == "https":
        return True
    return parsed.scheme == "http" and (parsed.hostname or "") in LOOPBACK_HOSTS


def is_loopback_redirect(uri: str) -> bool:
    return (urlparse(uri).hostname or "") in LOOPBACK_HOSTS


def redirect_host(uri: str) -> str:
    parsed = urlparse(uri)
    return parsed.netloc


def append_query(uri: str, params: dict[str, str | None]) -> str:
    parsed = urlparse(uri)
    extra = urlencode({key: value for key, value in params.items() if value is not None})
    query = f"{parsed.query}&{extra}" if parsed.query else extra
    return urlunparse(parsed._replace(query=query))


def grant_scopes(requested: str | None, can_write: bool) -> str:
    """Scopes que se otorgan: los pedidos que existen, limitados a lo que el usuario puede hacer."""
    asked = set((requested or " ".join(SUPPORTED_SCOPES)).split()) & set(SUPPORTED_SCOPES)
    asked.add(SCOPE_READ)
    if not can_write:
        asked.discard(SCOPE_WRITE)
    return " ".join(scope for scope in SUPPORTED_SCOPES if scope in asked)


def mcp_resource_url(public_base: str, tenant_slug: str) -> str:
    return f"{public_base}/mcp/{tenant_slug}"


def slug_from_resource(public_base: str, resource: str) -> str | None:
    prefix = f"{public_base}/mcp/"
    candidate = resource.rstrip("/")
    if not candidate.lower().startswith(prefix.lower()):
        return None
    slug = candidate[len(prefix):]
    return slug if slug and "/" not in slug else None
