from datetime import date

import pytest

from src.core.exceptions.bad_request_exception import BadRequestException
from src.shared.enums.file_kind_enum import FileKind
from src.shared.enums.project_document_type_enum import ProjectDocumentType
from src.shared.enums.work_item_kind_enum import WorkItemKind
from src.shared.helpers.imports.classify_project_document_helper import classify_project_document
from src.shared.helpers.imports.pick_latest_documents_helper import pick_latest_documents
from src.shared.helpers.imports.validate_import_work_items_helper import validate_import_work_items
from src.shared.schemas.import_proposal_schemas import ProposalWorkItemSchema


def item(id_: str, weight: int, kind=WorkItemKind.PAYMENT, start=None) -> ProposalWorkItemSchema:
    return ProposalWorkItemSchema(id=id_, name=id_, planned_start=start, planned_date=date(2027, 5, 1), weight_bp=weight, kind=kind)


@pytest.mark.unit
class TestClassifyProjectDocument:
    @pytest.mark.parametrize(
        ("filename", "kind", "workbook", "expected"),
        [
            ("cualquiera.xlsx", FileKind.XLSX, ProjectDocumentType.GANTT, ProjectDocumentType.GANTT),
            ("Presupuesto final.xlsx", FileKind.XLSX, None, ProjectDocumentType.BUDGET),
            ("Ficha proyecto.pdf", FileKind.PDF, None, ProjectDocumentType.DATA_SHEET),
            ("Plano planta tipo.pdf", FileKind.PDF, None, ProjectDocumentType.PLAN),
            ("arquitectura.dwg", FileKind.DWG, None, ProjectDocumentType.PLAN),
            ("EETT eléctricas.pdf", FileKind.PDF, None, ProjectDocumentType.SPECIALTY),
            ("foto.jpg", FileKind.JPEG, None, ProjectDocumentType.OTHER),
        ],
    )
    def test_classifies_by_content_or_name(self, filename, kind, workbook, expected):
        assert classify_project_document(filename, kind, workbook) == expected


@pytest.mark.unit
class TestPickLatestDocuments:
    def test_keeps_the_newest_of_each_type(self):
        latest = pick_latest_documents([("gantt", "nueva"), ("presupuesto", "p"), ("gantt", "vieja")])

        assert latest == {ProjectDocumentType.GANTT: "nueva", ProjectDocumentType.BUDGET: "p"}


@pytest.mark.unit
class TestValidateImportWorkItems:
    def test_accepts_weights_that_sum_100(self):
        validate_import_work_items([item("P1", 6000), item("P2", 4000), item("H1", 0, WorkItemKind.CONTROL)])

    @pytest.mark.parametrize(
        "items",
        [
            [item("P1", 6000), item("P2", 3999)],
            [item("P1", 5000), item("P1", 5000)],
            [item("P1", 10000), item("H1", 1, WorkItemKind.CONTROL)],
            [item("P1", 10000, start=date(2027, 6, 1))],
        ],
    )
    def test_rejects_invalid_work_items(self, items):
        with pytest.raises(BadRequestException):
            validate_import_work_items(items)
