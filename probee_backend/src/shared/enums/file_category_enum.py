from enum import StrEnum


class FileCategory(StrEnum):
    EVIDENCE_PHOTO = "evidence_photo"
    DOCUMENT = "document"
    ATTACHMENT = "attachment"
    EVIDENCE_MEDIA = "evidence_media"
    PLAN_IMAGE = "plan_image"
