from collections.abc import Sequence
from typing import TypeVar

from src.shared.enums.project_document_type_enum import ProjectDocumentType

Document = TypeVar("Document")


def pick_latest_documents(
    documents: Sequence[tuple[str, Document]],
) -> dict[ProjectDocumentType, Document]:
    """El documento más nuevo de cada tipo. `documents` viene del más nuevo al más antiguo, como (tipo, documento)."""
    latest: dict[ProjectDocumentType, Document] = {}
    for doc_type, document in documents:
        latest.setdefault(ProjectDocumentType(doc_type), document)
    return latest
