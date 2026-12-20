"""Presupuesto y Gantt en PDF: páginas, respuesta del modelo y el mismo armado que el Excel."""

import json
from pathlib import Path

import pytest

from src.shared.enums.file_kind_enum import FileKind
from src.shared.enums.project_document_type_enum import ProjectDocumentType
from src.shared.helpers.imports.build_import_proposal_helper import build_import_proposal
from src.shared.helpers.imports.classify_project_document_helper import classify_project_document
from src.shared.helpers.imports.page_numbers_helper import join_page_numbers
from src.shared.helpers.imports.pdf_transcription_prompt_helper import KIND_BUDGET, KIND_GANTT, parse_transcription_reply
from src.shared.helpers.imports.read_budget_workbook_helper import read_budget_workbook
from src.shared.helpers.imports.read_gantt_workbook_helper import read_gantt_workbook
from src.shared.helpers.imports.read_pdf_pages_helper import PdfPage, read_pdf_pages
from src.shared.helpers.imports.read_pdf_transcription_helper import budget_from_transcription, gantt_from_transcription
from src.shared.helpers.imports.tests.pdf_support import budget_pdf, build_text_pdf, gantt_pdf
from src.shared.helpers.plans.tests.drawing_support import build_pdf
from src.shared.schemas.pdf_transcription_schemas import PdfTranscriptionSchema

FIXTURES = Path(__file__).resolve().parents[5] / "test" / "fixtures" / "imports"
BUDGET_XLSX = (FIXTURES / "presupuesto_mirador_reducido.xlsx").read_bytes()
GANTT_XLSX = (FIXTURES / "gantt_mirador_reducida.xlsx").read_bytes()
PAGES = [PdfPage(number=3, text="..."), PdfPage(number=4, text="...")]


def full_transcription(document, kind: str) -> PdfTranscriptionSchema:
    """Lo que transcribiría un modelo que lee bien todas las páginas."""
    transcription = PdfTranscriptionSchema(kind=kind, total_pages=len(document.replies))
    for page, reply in document.replies.items():
        batch = parse_transcription_reply(kind, json.dumps(reply), [PdfPage(number=page, text="")])
        transcription.pages_read.append(page)
        transcription.budget_rows.extend(batch.budget_rows)
        transcription.activities.extend(batch.activities)
        transcription.direct_cost = transcription.direct_cost or batch.direct_cost
        transcription.parameters = transcription.parameters or batch.parameters
        transcription.cutoff_date = transcription.cutoff_date or batch.cutoff_date
    return transcription


def comparable(work_items):
    return [
        (item.id, item.name, item.edt_code, item.chapter, item.level, item.planned_start, item.planned_date, item.weight_bp, item.kind, item.declared_pct, item.planned_pct)
        for item in work_items
    ]


@pytest.mark.unit
class TestPdfPages:
    def test_sends_the_text_of_pages_that_have_it(self):
        pages, total = read_pdf_pages(build_text_pdf([["Ítem 1.1 Instalación de faenas gl 1 4.200 4.200"] * 3, ["Costo directo 68.228,92"] * 3]), 30)

        assert total == 2
        assert pages[0].text.startswith("Ítem 1.1 Instalación de faenas") and pages[0].image is None

    def test_sends_an_image_of_a_scanned_page(self):
        pages, _ = read_pdf_pages(build_pdf(pages=1), 30)

        assert pages[0].image.startswith(b"\x89PNG")

    def test_reads_up_to_the_page_limit(self):
        pages, total = read_pdf_pages(build_text_pdf([["Página con texto suficiente para leerla bien"]] * 5), 2)

        assert ([page.number for page in pages], total) == ([1, 2], 5)

    def test_a_broken_pdf_is_an_error(self):
        with pytest.raises(ValueError):
            read_pdf_pages(b"no es un pdf", 30)

    def test_joins_page_numbers_in_spanish(self):
        assert join_page_numbers([3]) == "la página 3"
        assert join_page_numbers([6, 4, 5, 1, 9], capitalize=True) == "Las páginas 1, 4 a 6 y 9"


@pytest.mark.unit
class TestTranscriptionReply:
    def test_reads_rows_with_chilean_numbers_and_fixes_pages_outside_the_batch(self):
        reply = '{"rows": [{"page": 3, "code": "2.1.", "description": "Excavación", "unit": "m3", "quantity": "1.250,5", "unitPrice": "0,32", "total": 400.16}, {"page": 9, "code": "2.2", "total": 10}], "directCost": {"page": 4, "value": "68.228,92"}}'

        batch = parse_transcription_reply(KIND_BUDGET, reply, PAGES)

        assert (batch.budget_rows[0].code, batch.budget_rows[0].quantity, batch.budget_rows[0].unit_price) == ("2.1", 1250.5, 0.32)
        assert batch.budget_rows[1].page == 3
        assert (batch.direct_cost, batch.direct_cost_page) == (68228.92, 4)

    def test_drops_invalid_rows_and_keeps_the_rest(self):
        reply = '{"activities": [{"page": 3, "edt": "3.1", "name": "Excavación", "start": "01-03-2027", "end": "2027-03-20"}, {"page": 3, "edt": "3.2", "name": "Moldaje", "start": "mañana"}, "basura"], "cutoffDate": "15-12-2027"}'

        batch = parse_transcription_reply(KIND_GANTT, reply, PAGES)

        assert [(row.edt_code, row.start.isoformat()) for row in batch.activities] == [("3.1", "2027-03-01")]
        assert (batch.dropped, batch.cutoff_date.isoformat(), batch.cutoff_page) == (2, "2027-12-15", 3)

    def test_a_reply_without_json_is_not_a_transcription(self):
        assert parse_transcription_reply(KIND_BUDGET, "No puedo leer el documento.", PAGES) is None
        assert parse_transcription_reply(KIND_GANTT, '{"rows": []}', PAGES) is None


@pytest.mark.unit
class TestSameAsExcel:
    def test_a_good_transcription_gives_the_same_work_items_and_weights_as_the_excel(self):
        budget_pdf_reading = budget_from_transcription(full_transcription(budget_pdf(BUDGET_XLSX), KIND_BUDGET), "01_Presupuesto.pdf")
        gantt_pdf_reading = gantt_from_transcription(full_transcription(gantt_pdf(GANTT_XLSX), KIND_GANTT), "02_Carta_Gantt.pdf")

        from_excel = build_import_proposal(None, read_budget_workbook(BUDGET_XLSX, "a.xlsx"), read_gantt_workbook(GANTT_XLSX, "b.xlsx"))
        from_pdf = build_import_proposal(None, budget_pdf_reading, gantt_pdf_reading)

        assert comparable(from_pdf.work_items) == comparable(from_excel.work_items)
        assert sum(item.weight_bp for item in from_pdf.work_items) == 10_000
        assert from_pdf.project.model_dump() == from_excel.project.model_dump()
        assert [warning.message for warning in from_pdf.warnings] == [warning.message for warning in from_excel.warnings]
        assert all(item.read_by_model and item.page and item.source.endswith(" · modelo") for item in from_pdf.work_items)
        assert from_pdf.work_items[0].source == "02_Carta_Gantt.pdf · página 1 · modelo"
        assert set(from_pdf.model_fields) == {"currency", "ufValue", "overheadPct", "profitPct", "vatPct", "cutoffDate", "startDate", "endDate"}
        assert from_excel.model_fields == []

    def test_what_does_not_add_up_appears_as_warnings_with_its_page(self):
        transcription = full_transcription(budget_pdf(BUDGET_XLSX), KIND_BUDGET)
        transcription.budget_rows[1].total = 999
        transcription.budget_rows.append(transcription.budget_rows[2].model_copy())
        transcription.direct_cost = 1

        budget = budget_from_transcription(transcription, "01_Presupuesto.pdf")

        assert budget.warnings[0] == "El modelo transcribió dos veces 1 ítems (1.2): se deja la primera."
        assert any(warning.startswith("Ítem 1.1 (01_Presupuesto.pdf · página 1 · modelo): cantidad × P.U. da 4.200,00") for warning in budget.warnings)
        assert any(warning.startswith("Los capítulos suman") for warning in budget.warnings)


@pytest.mark.unit
class TestClassification:
    def test_a_pdf_named_as_budget_or_gantt_goes_to_the_model_reader(self):
        assert classify_project_document("01_Presupuesto.pdf", FileKind.PDF) == ProjectDocumentType.BUDGET
        assert classify_project_document("02_Carta_Gantt.pdf", FileKind.PDF) == ProjectDocumentType.GANTT
        assert classify_project_document("04_Ficha_proyecto.pdf", FileKind.PDF) == ProjectDocumentType.DATA_SHEET
