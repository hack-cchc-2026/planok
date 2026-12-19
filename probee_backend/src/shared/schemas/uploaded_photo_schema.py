from pydantic import BaseModel

from src.shared.schemas.photo_meta_schema import PhotoMetaSchema


class UploadedPhotoSchema(BaseModel):
    content: bytes
    meta: PhotoMetaSchema
