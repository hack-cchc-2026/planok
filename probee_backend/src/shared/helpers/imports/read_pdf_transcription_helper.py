"""Pasa lo transcrito por el modelo por los mismos armados del Excel: capítulos, verificaciones, pisos y pesos."""

import re

from src.shared.helpers.imports.read_budget_workbook_helper import BudgetSourceRow, assemble_budget
from src.shared.helpers.imports.read_gantt_workbook_helper import GanttSourceRow, assemble_gantt
from src.shared.schemas.import_read_schemas import BudgetParametersSchema, BudgetReadSchema, GanttReadSchema
from src.shared.schemas.pdf_transcription_schemas import PdfTranscriptionSchema

PDF_SHEET_NAME = "PDF"
_CODE = re.compile(r"^[0-9A-Za-z]+(\.[0-9A-Za-z]+)*$")


def model_source(filename: str, page: int | None) -> str:
    return f"{filename} · página {page} · modelo" if page else f"{filename} · modelo"


def _keep_first(codes: list[str], label: str) -> tuple[set[int], list[str]]:
    """Índices de las filas repetidas (mismo código) que se omiten, y su advertencia."""
    seen: set[str] = set()
    repeated: set[int] = set()
    for index, code in enumerate(codes):
        if code in seen:
            repeated.add(index)
        seen.add(code)
    if not repeated:
        return repeated, []
    sample = ", ".join(sorted({codes[index] for index in repeated})[:5])
    return repeated, [f"El modelo transcribió dos veces {len(repeated)} {label} ({sample}): se deja la primera."]


def budget_from_transcription(transcription: PdfTranscriptionSchema, filename: str) -> BudgetReadSchema:
    warnings = list(transcription.warnings)
    valid = [row for row in transcription.budget_rows if _CODE.match(row.code)]
    if len(valid) < len(transcription.budget_rows):
        warnings.append(f"{len(transcription.budget_rows) - len(valid)} filas del PDF no tienen un código de ítem válido y se omiten.")
    repeated, repeated_warnings = _keep_first([row.code for row in valid], "ítems")
    warnings.extend(repeated_warnings)

    rows = [
        BudgetSourceRow(
            code=row.code,
            description=row.description,
            unit=row.unit,
            quantity=row.quantity,
            unit_price=row.unit_price,
            total=row.total,
            source=model_source(filename, row.page),
            page=row.page,
        )
        for index, row in enumerate(valid)
        if index not in repeated
    ]
    parameters = BudgetParametersSchema()
    if transcription.parameters is not None:
        found = transcription.parameters
        parameters = BudgetParametersSchema(
            currency=found.currency,
            uf_value=found.uf_value,
            overhead_pct=found.overhead_pct,
            profit_pct=found.profit_pct,
            vat_pct=found.vat_pct,
            source=model_source(filename, found.page),
        )
    budget = assemble_budget(rows, transcription.direct_cost, parameters, PDF_SHEET_NAME, warnings)
    budget.read_by_model = True
    return budget


def gantt_from_transcription(transcription: PdfTranscriptionSchema, filename: str) -> GanttReadSchema:
    warnings = list(transcription.warnings)
    valid = [row for row in transcription.activities if _CODE.match(row.edt_code)]
    if len(valid) < len(transcription.activities):
        warnings.append(f"{len(transcription.activities) - len(valid)} actividades del PDF no tienen una EDT válida y se omiten.")
    repeated, repeated_warnings = _keep_first([row.edt_code for row in valid], "actividades")
    warnings.extend(repeated_warnings)

    rows = [
        GanttSourceRow(
            row=position,
            edt_code=row.edt_code,
            name=row.name,
            duration_days=row.duration_days,
            start=row.start,
            end=row.end,
            planned_pct=row.planned_pct,
            actual_pct=row.actual_pct,
            predecessors=row.predecessors,
            activity_id=row.activity_id,
            source=model_source(filename, row.page),
            page=row.page,
        )
        for position, row in enumerate((row for index, row in enumerate(valid) if index not in repeated), start=1)
    ]
    gantt = assemble_gantt(rows, PDF_SHEET_NAME, filename, transcription.cutoff_date, warnings)
    gantt.read_by_model = True
    return gantt
