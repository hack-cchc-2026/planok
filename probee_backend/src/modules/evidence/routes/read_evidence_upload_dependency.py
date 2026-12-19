from fastapi import File, Form, UploadFile

from src.core.config import settings
from src.core.exceptions.bad_request_exception import BadRequestException
from src.shared.constants.evidence_constants import MAX_COMMENT_LENGTH
from src.shared.enums.result_enum import Result
from src.shared.helpers.evidence.parse_criteria_met_helper import parse_criteria_met
from src.shared.helpers.evidence.parse_photos_meta_helper import parse_photos_meta
from src.shared.schemas.evidence_upload_schema import EvidenceUploadSchema
from src.shared.schemas.uploaded_photo_schema import UploadedPhotoSchema


async def read_evidence_upload(
    work_item_id: str = Form(alias="workItemId"),
    result: Result = Form(),
    criteria_met: str = Form(default="[]", alias="criteriaMet"),
    comment: str = Form(default="", max_length=MAX_COMMENT_LENGTH),
    photos_meta: str = Form(alias="photosMeta"),
    photos: list[UploadFile] = File(),
    progress_pct: float | None = Form(default=None, alias="progressPct"),
) -> EvidenceUploadSchema:
    """Lee el formulario multipart de una evidencia (lo comparten la ruta por proyecto y la antigua)."""
    parsed_photos_meta = parse_photos_meta(photos_meta)

    if len(parsed_photos_meta) != len(photos):
        raise BadRequestException("Los datos de las fotos no coinciden con las fotos", "photosMeta")

    uploaded_photos = [
        UploadedPhotoSchema(
            content=await photo.read(settings.max_photo_bytes + 1),
            meta=meta,
        )
        for photo, meta in zip(photos, parsed_photos_meta, strict=True)
    ]

    return EvidenceUploadSchema(
        work_item_id=work_item_id,
        result=result,
        criteria_met=parse_criteria_met(criteria_met),
        comment=comment,
        photos=uploaded_photos,
        progress_pct=progress_pct,
    )
