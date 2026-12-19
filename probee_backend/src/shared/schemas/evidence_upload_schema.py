from pydantic import BaseModel

from src.shared.enums.result_enum import Result
from src.shared.schemas.uploaded_photo_schema import UploadedPhotoSchema


class EvidenceUploadSchema(BaseModel):
    work_item_id: str
    result: Result
    criteria_met: list[str]
    comment: str
    photos: list[UploadedPhotoSchema]
    # Solo en proyectos que se pagan por avance parcial: el % de la partida que se ve ejecutado.
    progress_pct: float | None = None
