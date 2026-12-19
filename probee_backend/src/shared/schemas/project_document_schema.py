from src.shared.enums.project_document_type_enum import ProjectDocumentType
from src.shared.schemas.stored_file_schemas import StoredFileSchema


class ProjectDocumentSchema(StoredFileSchema):
    doc_type: ProjectDocumentType
