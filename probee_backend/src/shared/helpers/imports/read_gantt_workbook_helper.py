"""Lector de la carta Gantt en Excel (hoja "Programa").

Columnas por encabezado: ID, EDT, Actividad, Duración, Predecesoras, Inicio, Fin, % Plan corte y % Real corte.
De cada actividad saca su capítulo (primer nivel de la EDT) y su piso (desde el nombre). Propone la fecha de
corte si la planilla la dice (una celda "Fecha de corte" o el encabezado de "% Plan corte").
"""

import io
import re
from dataclasses import dataclass
from datetime import date

from openpyxl import load_workbook

from src.shared.helpers.imports.normalize_text_helper import normalize_text
from src.shared.helpers.imports.parse_date_helper import parse_date
from src.shared.helpers.imports.parse_floor_helper import parse_floor
from src.shared.helpers.imports.parse_number_helper import parse_number
from src.shared.schemas.import_read_schemas import GanttActivityReadSchema, GanttReadSchema

HEADER_SCAN_ROWS = 40
PREFERRED_SHEET = "programa"

COLUMN_ALIASES: dict[str, tuple[str, ...]] = {
    "activity_id": ("id", "n", "no", "nro"),
    "edt": ("edt", "wbs", "eda"),
    "name": ("actividad", "nombre", "tarea", "nombre de tarea", "descripcion"),
    "duration": ("duracion", "dur", "dias", "duracion dias"),
    "predecessors": ("predecesoras", "predecesores", "pred"),
    "start": ("inicio", "comienzo", "fecha inicio", "fecha de inicio"),
    "end": ("fin", "termino", "fecha fin", "fecha de termino", "fecha termino"),
}
REQUIRED_COLUMNS = ("edt", "name", "start", "end")


def _match_columns(row: tuple) -> dict[str, int]:
    columns: dict[str, int] = {}
    for index, cell in enumerate(row):
        header = normalize_text(cell)
        if not header:
            continue
        if "%" in header or "avance" in header:
            if "plan" in header and "planned_pct" not in columns:
                columns["planned_pct"] = index
            elif "real" in header and "actual_pct" not in columns:
                columns["actual_pct"] = index
            continue
        for key, aliases in COLUMN_ALIASES.items():
            if key not in columns and (header in aliases or any(header.startswith(f"{alias} ") for alias in aliases)):
                columns[key] = index
                break
    return columns


def _find_header(rows: list[tuple]) -> tuple[int, dict[str, int]] | None:
    for index, row in enumerate(rows[:HEADER_SCAN_ROWS]):
        columns = _match_columns(row)
        if all(key in columns for key in REQUIRED_COLUMNS):
            return index, columns
    return None


def _cell(row: tuple, columns: dict[str, int], key: str) -> object:
    index = columns.get(key)
    return row[index] if index is not None and index < len(row) else None


def _edt_text(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip().rstrip(".")


def _percent(value: object) -> float | None:
    number = parse_number(value)
    if number is None:
        return None
    if isinstance(value, int | float) and 0 <= number <= 1:
        return round(number * 100, 4)
    return number


def _find_cutoff_date(rows: list[tuple], header_index: int, columns: dict[str, int]) -> date | None:
    # 1) Una celda que dice "corte" con la fecha en la misma celda o en la de al lado.
    for row in rows[: header_index + 1]:
        for index, cell in enumerate(row):
            if "corte" in normalize_text(cell):
                in_cell = parse_date(cell) if isinstance(cell, str) else None
                if in_cell:
                    return in_cell
                for neighbour in row[index + 1: index + 3]:
                    found = parse_date(neighbour)
                    if found:
                        return found
    # 2) El encabezado de "% Plan corte (15-12-2027)".
    header = rows[header_index]
    for key in ("planned_pct", "actual_pct"):
        index = columns.get(key)
        if index is not None:
            found = parse_date(header[index]) if isinstance(header[index], str) else None
            if found:
                return found
    return None


@dataclass
class GanttSourceRow:
    """Una actividad ya leída (de la planilla o transcrita por el modelo desde un PDF)."""

    row: int
    edt_code: str
    name: str
    duration_days: float | None
    start: date | None
    end: date | None
    planned_pct: float | None
    actual_pct: float | None
    predecessors: str | None
    activity_id: str | None
    source: str
    page: int | None = None


def assemble_gantt(
    rows: list[GanttSourceRow],
    sheet_name: str,
    filename: str,
    cutoff_date: date | None,
    warnings: list[str] | None = None,
) -> GanttReadSchema:
    """Capítulo, piso y filas resumen de cada actividad: lo mismo para la planilla que para el PDF."""
    warnings = list(warnings or [])
    edts = [row.edt_code for row in rows]
    activities: list[GanttActivityReadSchema] = []
    for row in rows:
        duration = row.duration_days
        if duration is None and row.start and row.end:
            duration = float((row.end - row.start).days)
        is_summary = any(other.startswith(f"{row.edt_code}.") for other in edts)
        if not is_summary and (row.start is None or row.end is None):
            warnings.append(f"Actividad {row.edt_code} «{row.name}» ({row.source}) no tiene fecha de inicio o de fin.")

        activities.append(
            GanttActivityReadSchema(
                row=row.row,
                activity_id=row.activity_id or None,
                edt_code=row.edt_code,
                name=row.name,
                duration_days=duration or 0.0,
                predecessors=row.predecessors or None,
                start=row.start,
                end=row.end,
                planned_pct=row.planned_pct,
                actual_pct=row.actual_pct,
                is_summary=is_summary,
                chapter_code=row.edt_code.split(".")[0].lstrip("0") or "0",
                level=parse_floor(row.name),
                source=row.source,
                page=row.page,
            )
        )

    if cutoff_date is None:
        warnings.append("La Gantt no dice la fecha de corte: indícala al revisar el proyecto.")

    return GanttReadSchema(
        sheet_name=sheet_name, filename=filename, activities=activities, cutoff_date=cutoff_date, warnings=warnings
    )


def read_gantt_workbook(data: bytes, file_label: str) -> GanttReadSchema | None:
    """Lee la Gantt. Devuelve None si ninguna hoja tiene EDT, actividad, inicio y fin."""
    workbook = load_workbook(io.BytesIO(data), data_only=True, read_only=True)
    try:
        sheets = {sheet.title: [tuple(row) for row in sheet.iter_rows(values_only=True)] for sheet in workbook.worksheets}
    finally:
        workbook.close()

    candidates = sorted(sheets, key=lambda title: 0 if normalize_text(title) == PREFERRED_SHEET else 1)
    found = next(((title, header) for title in candidates if (header := _find_header(sheets[title]))), None)
    if found is None:
        return None

    sheet_name, (header_index, columns) = found
    rows = sheets[sheet_name]
    warnings: list[str] = []
    read: list[GanttSourceRow] = []

    for number, row in enumerate(rows[header_index + 1:], start=header_index + 2):
        edt = _edt_text(_cell(row, columns, "edt"))
        name = str(_cell(row, columns, "name") or "").strip()
        if not edt and not name:
            continue
        if not edt or not re.match(r"^[0-9A-Za-z]+(\.[0-9A-Za-z]+)*$", edt):
            # Una nota o leyenda al pie (sin fechas ni duración) se ignora sin aviso.
            has_schedule = any(_cell(row, columns, key) not in (None, "") for key in ("start", "end", "duration"))
            if has_schedule:
                warnings.append(f"Fila {number} de la hoja {sheet_name}: «{name or edt}» no tiene EDT válida y se omite.")
            continue
        predecessors = _cell(row, columns, "predecessors")
        read.append(
            GanttSourceRow(
                row=number,
                edt_code=edt,
                name=name,
                duration_days=parse_number(_cell(row, columns, "duration")),
                start=parse_date(_cell(row, columns, "start")),
                end=parse_date(_cell(row, columns, "end")),
                planned_pct=_percent(_cell(row, columns, "planned_pct")),
                actual_pct=_percent(_cell(row, columns, "actual_pct")),
                predecessors=str(predecessors).strip() if predecessors not in (None, "") else None,
                activity_id=_edt_text(_cell(row, columns, "activity_id")) or None,
                source=f"{file_label} · hoja {sheet_name} · fila {number}",
            )
        )

    return assemble_gantt(read, sheet_name, file_label, _find_cutoff_date(rows, header_index, columns), warnings)
