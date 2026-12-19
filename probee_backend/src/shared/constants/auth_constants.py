TOKEN_ISSUER = "probee"
TOKEN_ALGORITHM = "HS256"
TENANT_TOKEN_AUDIENCE = "probee:tenant"
PLATFORM_TOKEN_AUDIENCE = "probee:platform"

MIN_JWT_SECRET_LENGTH = 32
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_BYTES = 72
MAX_EMAIL_LENGTH = 254
MAX_USER_NAME_LENGTH = 80

INVALID_CREDENTIALS_MESSAGE = "El correo, la contraseña o la organización no son correctos"
INVALID_PLATFORM_CREDENTIALS_MESSAGE = "El correo o la contraseña no son correctos"
SESSION_EXPIRED_MESSAGE = "Tu sesión terminó. Vuelve a ingresar"
