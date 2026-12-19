SCOPE_READ = "probee:read"
SCOPE_WRITE = "probee:write"
SUPPORTED_SCOPES = (SCOPE_READ, SCOPE_WRITE)

AUTHORIZATION_CODE_MINUTES = 10
ACCESS_TOKEN_MINUTES = 60
REFRESH_TOKEN_DAYS = 30
AUTHORIZE_REQUEST_MINUTES = 10
AUTHORIZE_REQUEST_AUDIENCE = "probee:oauth-request"
MCP_TOKEN_TYPE = "mcp"

MAX_REDIRECT_URIS = 5
MAX_CLIENT_NAME_LENGTH = 120

SCOPE_LABELS = {
    SCOPE_READ: "Consultar el proyecto, el panel, las evidencias y los documentos según tus permisos",
    SCOPE_WRITE: "Registrar o cambiar datos según tus permisos (registrar y corregir evidencias con fotos, videos y audios, revisar, subir documentos, administrar usuarios)",
}

MCP_PROTOCOL_VERSIONS = ("2025-11-25", "2025-06-18", "2025-03-26")
