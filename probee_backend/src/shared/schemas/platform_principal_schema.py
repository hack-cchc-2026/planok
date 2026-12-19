from pydantic import BaseModel


class PlatformPrincipalSchema(BaseModel):
    admin_id: str
    name: str
    email: str
