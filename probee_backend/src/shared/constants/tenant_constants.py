import re

# Organización de demostración creada por la migración 002. Recibe los datos que existían antes.
DEMO_TENANT_ID = "00000000-0000-0000-0000-000000000001"

SLUG_PATTERN = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,38}[a-z0-9])?$")
MAX_SLUG_LENGTH = 40
MAX_TENANT_NAME_LENGTH = 120
RESERVED_SLUGS = frozenset(
    {"admin", "api", "app", "auth", "mcp", "oauth", "platform", "static", "www"}
)
