from pydantic import BaseModel

from src.shared.schemas.photo_schema import PhotoSchema


class AnalyzedPhotoSchema(BaseModel):
    photo: PhotoSchema
    key: str
    content_type: str
    content: bytes
