from datetime import datetime

from src.core.config import settings
from src.modules.stored_file.models.stored_file_model import StoredFile
from src.shared.constants.file_constants import SIGNED_URL_SECONDS
from src.shared.helpers.files.sign_file_url_helper import sign_file_url
from src.shared.schemas.stored_file_schemas import StoredFileSchema

# Ruta que ve el navegador: el proxy del frontend reenvía /api/* a /api/v1/*.
BROWSER_API_BASE = "/api"


def build_file_url(tenant_id: str, file_id: str, now: datetime) -> str:
    expires_at = int(now.timestamp()) + SIGNED_URL_SECONDS
    return sign_file_url(BROWSER_API_BASE, settings.jwt_secret, tenant_id, file_id, expires_at)


def build_stored_file_schema(stored_file: StoredFile, now: datetime) -> StoredFileSchema:
    return StoredFileSchema(
        id=stored_file.id,
        category=stored_file.category,
        kind=stored_file.kind,
        filename=stored_file.filename,
        content_type=stored_file.content_type,
        size_bytes=stored_file.size_bytes,
        description=stored_file.description,
        summary=stored_file.summary,
        uploaded_by_name=stored_file.uploaded_by_name,
        created_at=stored_file.created_at,
        url=build_file_url(stored_file.tenant_id, stored_file.id, now),
    )
