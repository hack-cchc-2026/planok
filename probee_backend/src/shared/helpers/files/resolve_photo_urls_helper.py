from datetime import datetime

from src.shared.helpers.files.build_stored_file_schema_helper import build_file_url
from src.shared.schemas.evidence_schema import EvidenceSchema

FILE_URL_PREFIX = "file:"


def resolve_photo_urls(evidence: EvidenceSchema, tenant_id: str, now: datetime) -> EvidenceSchema:
    """Las fotos subidas se guardan como "file:<id>"; al leerlas se entregan como enlace firmado."""
    photos = [
        photo.model_copy(update={"url": build_file_url(tenant_id, photo.url.removeprefix(FILE_URL_PREFIX), now)})
        if photo.url.startswith(FILE_URL_PREFIX)
        else photo
        for photo in evidence.photos
    ]
    media = [
        item.model_copy(update={"url": build_file_url(tenant_id, item.url.removeprefix(FILE_URL_PREFIX), now)})
        if item.url.startswith(FILE_URL_PREFIX)
        else item
        for item in evidence.media
    ]
    return evidence.model_copy(update={"photos": photos, "media": media})
