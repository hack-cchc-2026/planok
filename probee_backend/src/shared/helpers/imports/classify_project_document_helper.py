from src.shared.enums.file_kind_enum import FileKind
from src.shared.enums.project_document_type_enum import ProjectDocumentType
from src.shared.helpers.imports.normalize_text_helper import normalize_text

DRAWING_KINDS = {FileKind.DWG, FileKind.DXF}


def classify_project_document(
    filename: str,
    kind: FileKind,
    workbook_type: ProjectDocumentType | None = None,
) -> ProjectDocumentType:
    """Tipo de un documento del proyecto según su contenido (planillas) o su nombre.

    `workbook_type` es lo que reconocieron los lectores en una planilla (presupuesto o Gantt).
    """
    name = normalize_text(filename)
    if kind == FileKind.XLSX:
        if workbook_type is not None:
            return workbook_type
        if "gantt" in name or "programa" in name or "carta" in name:
            return ProjectDocumentType.GANTT
        if "presupuesto" in name or "itemizado" in name:
            return ProjectDocumentType.BUDGET
        return ProjectDocumentType.OTHER
    if kind == FileKind.PDF and ("presupuesto" in name or "itemizado" in name):
        return ProjectDocumentType.BUDGET
    if kind == FileKind.PDF and ("gantt" in name or "programa" in name or "carta" in name):
        return ProjectDocumentType.GANTT
    if kind in DRAWING_KINDS or "plano" in name or "planta" in name:
        return ProjectDocumentType.PLAN
    if kind == FileKind.PDF and ("especialidad" in name or "eett" in name or "especificacion" in name):
        return ProjectDocumentType.SPECIALTY
    if kind == FileKind.PDF and ("ficha" in name or "antecedentes" in name or "resumen" in name):
        return ProjectDocumentType.DATA_SHEET
    return ProjectDocumentType.OTHER
