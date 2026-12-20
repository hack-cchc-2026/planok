"""Lector del presupuesto en Excel: capítulos, ítems, costo directo y parámetros (UF, GG, utilidades, IVA).

Encuentra la hoja y las columnas por sus encabezados. Cuando algo no cuadra (cantidad × P.U. distinto
del total, capítulos que no suman el costo directo) deja una advertencia y sigue: no es un error.
"""

import io
import re
from dataclasses import dataclass, field, replace

from openpyxl import load_workbook

from src.shared.helpers.imports.normalize_text_helper import normalize_text
from src.shared.helpers.imports.parse_number_helper import parse_number
from src.shared.schemas.import_read_schemas import (
    BudgetChapterReadSchema,
    BudgetItemReadSchema,
    BudgetParametersSchema,
    BudgetReadSchema,
)

HEADER_SCAN_ROWS = 40
# Diferencia aceptada entre cantidad × P.U. y el total: redondeos de la planilla.
RELATIVE_TOLERANCE = 0.005
ABSOLUTE_TOLERANCE = 1.0

# Encabezados posibles de cada columna, ya normalizados (minúsculas, sin tildes ni signos).
COLUMN_ALIASES: dict[str, tuple[str, ...]] = {
    "code": ("item", "items", "codigo", "cod", "partida", "n", "no", "nro"),
    "description": ("descripcion", "designacion", "detalle", "glosa", "partida descripcion"),
    "unit": ("unidad", "un", "und", "ud", "unid"),
    "quantity": ("cantidad", "cant"),
    "unit_price": ("p u", "pu", "precio unitario", "p unitario", "precio unit", "valor unitario"),
    "total": ("total", "precio total", "valor total", "subtotal", "monto", "total uf", "total $"),
}
REQUIRED_COLUMNS = ("code", "description", "total")

_PERCENT_IN_LABEL = re.compile(r"(\d+(?:[.,]\d+)?)\s*%")


@dataclass
class _Row:
    number: int
    code: str
    description: str
    unit: str | None
    quantity: float | None
    unit_price: float | None
    total: float | None


@dataclass
class _Reading:
    rows: list[_Row] = field(default_factory=list)
    footer: list[tuple[int, list[object]]] = field(default_factory=list)


def _match_columns(row: tuple) -> dict[str, int]:
    columns: dict[str, int] = {}
    for index, cell in enumerate(row):
        header = normalize_text(cell)
        if not header:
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


def _code_text(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip().rstrip(".")


def _chapter_of(code: str) -> str:
    return code.split(".")[0].lstrip("0") or "0"


def _normalize_code(code: str) -> str:
    return ".".join(part.lstrip("0") or "0" for part in code.split("."))


def _read_sheet(rows: list[tuple], header_index: int, columns: dict[str, int]) -> _Reading:
    reading = _Reading()
    for offset, row in enumerate(rows[header_index + 1:], start=header_index + 2):
        code = _code_text(_cell(row, columns, "code"))
        description = str(_cell(row, columns, "description") or "").strip()
        if not code and not description:
            continue
        if not code or not re.match(r"^[0-9A-Za-z]+(\.[0-9A-Za-z]+)*$", code):
            reading.footer.append((offset, list(row)))
            continue
        unit = _cell(row, columns, "unit")
        reading.rows.append(
            _Row(
                number=offset,
                code=_normalize_code(code),
                description=description,
                unit=str(unit).strip() if unit not in (None, "") else None,
                quantity=parse_number(_cell(row, columns, "quantity")),
                unit_price=parse_number(_cell(row, columns, "unit_price")),
                total=parse_number(_cell(row, columns, "total")),
            )
        )
    return reading


def _label_and_value(cells: list[object]) -> tuple[str, float | None]:
    texts = [str(cell) for cell in cells if isinstance(cell, str) and cell.strip()]
    numbers = [parse_number(cell) for cell in cells if isinstance(cell, int | float) and not isinstance(cell, bool)]
    return " ".join(texts), (numbers[0] if numbers else None)


def _percent(label: str, value: float | None) -> float | None:
    in_label = _PERCENT_IN_LABEL.search(label)
    if in_label:
        return parse_number(in_label.group(1))
    if value is None:
        return None
    return round(value * 100, 4) if 0 < value <= 1 else value


def _read_parameters(lines: list[tuple[str, list[object]]]) -> BudgetParametersSchema:
    parameters = BudgetParametersSchema()
    for source, cells in lines:
        label, value = _label_and_value(cells)
        text = normalize_text(label)
        if not text:
            continue
        found = False
        if re.search(r"\buf\b", text) and value is not None and value > 1000 and parameters.uf_value is None:
            parameters.uf_value = value
            found = True
        elif ("gastos generales" in text or re.search(r"\bgg\b", text)) and parameters.overhead_pct is None:
            parameters.overhead_pct = _percent(label, value)
            found = parameters.overhead_pct is not None
        elif "utilidad" in text and parameters.profit_pct is None:
            parameters.profit_pct = _percent(label, value)
            found = parameters.profit_pct is not None
        elif re.search(r"\biva\b", text) and parameters.vat_pct is None:
            parameters.vat_pct = _percent(label, value)
            found = parameters.vat_pct is not None
        if re.search(r"\buf\b", text) and parameters.currency is None:
            parameters.currency = "UF"
        if found and parameters.source is None:
            parameters.source = source
    return parameters


def _is_close(expected: float, actual: float) -> bool:
    return abs(expected - actual) <= max(ABSOLUTE_TOLERANCE, abs(actual) * RELATIVE_TOLERANCE)


def _format(amount: float) -> str:
    return f"{amount:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")


@dataclass
class BudgetSourceRow:
    """Una fila del presupuesto ya leída (de la planilla o transcrita por el modelo desde un PDF)."""

    code: str
    description: str
    unit: str | None
    quantity: float | None
    unit_price: float | None
    total: float | None
    source: str
    page: int | None = None


def assemble_budget(
    rows: list[BudgetSourceRow],
    declared_direct_cost: float | None,
    parameters: BudgetParametersSchema,
    sheet_name: str,
    warnings: list[str] | None = None,
) -> BudgetReadSchema:
    """Capítulos, ítems, costo directo y verificaciones: lo mismo para la planilla que para el PDF.

    Verifica que cantidad × P.U. dé el total y que los capítulos sumen el costo directo; si algo no
    cuadra deja una advertencia y sigue.
    """
    warnings = list(warnings or [])
    rows = [replace(row, code=_normalize_code(row.code)) for row in rows]
    codes = [row.code for row in rows]
    # Un código que tiene hijos ("2.1" con "2.1.1") es un grupo: su total ya está en los hijos.
    group_codes = {code for code in codes if any(other.startswith(f"{code}.") for other in codes)}

    chapter_rows: dict[str, BudgetSourceRow] = {}
    items: list[BudgetItemReadSchema] = []
    for row in rows:
        if "." not in row.code:
            chapter_rows.setdefault(row.code, row)
            continue
        if row.code in group_codes:
            continue

        total = row.total
        if row.quantity is not None and row.unit_price is not None:
            product = row.quantity * row.unit_price
            if total is None:
                total = product
            elif not _is_close(product, total):
                warnings.append(
                    f"Ítem {row.code} ({row.source}): cantidad × P.U. da {_format(product)}, "
                    f"pero el total dice {_format(total)}."
                )
        if total is None:
            warnings.append(f"Ítem {row.code} ({row.source}) no tiene total: se toma como 0.")
            total = 0.0

        items.append(
            BudgetItemReadSchema(
                code=row.code,
                chapter_code=_chapter_of(row.code),
                description=row.description,
                unit=row.unit,
                quantity=row.quantity,
                unit_price=row.unit_price,
                total=total,
                source=row.source,
                page=row.page,
            )
        )

    chapters: list[BudgetChapterReadSchema] = []
    chapter_codes = list(dict.fromkeys([*chapter_rows, *(item.chapter_code for item in items)]))
    for code in chapter_codes:
        chapter_items = [item for item in items if item.chapter_code == code]
        row = chapter_rows.get(code)
        items_total = sum(item.total for item in chapter_items)
        direct_cost = items_total if chapter_items else (row.total or 0.0) if row else 0.0
        if row and chapter_items and row.total is not None and not _is_close(items_total, row.total):
            warnings.append(
                f"Capítulo {code} «{row.description}»: sus ítems suman {_format(items_total)}, "
                f"pero el capítulo dice {_format(row.total)}. Se usa la suma de los ítems."
            )
        chapters.append(
            BudgetChapterReadSchema(
                code=code,
                name=row.description if row else f"Capítulo {code}",
                direct_cost=direct_cost,
                source=row.source if row else chapter_items[0].source,
                page=row.page if row else chapter_items[0].page,
            )
        )

    chapters_total = sum(chapter.direct_cost for chapter in chapters)
    if declared_direct_cost is not None and not _is_close(chapters_total, declared_direct_cost):
        warnings.append(
            f"Los capítulos suman {_format(chapters_total)}, pero el costo directo del presupuesto es "
            f"{_format(declared_direct_cost)}."
        )
    if declared_direct_cost is None:
        warnings.append("No encontré la fila «Costo directo»: se usa la suma de los capítulos.")

    return BudgetReadSchema(
        sheet_name=sheet_name,
        chapters=chapters,
        items=items,
        direct_cost=declared_direct_cost if declared_direct_cost is not None else chapters_total,
        parameters=parameters,
        warnings=warnings,
    )


def read_budget_workbook(data: bytes, file_label: str) -> BudgetReadSchema | None:
    """Lee el presupuesto. Devuelve None si ninguna hoja tiene los encabezados de un presupuesto."""
    workbook = load_workbook(io.BytesIO(data), data_only=True, read_only=True)
    try:
        sheets = {sheet.title: [tuple(row) for row in sheet.iter_rows(values_only=True)] for sheet in workbook.worksheets}
    finally:
        workbook.close()

    candidates = sorted(sheets, key=lambda title: 0 if "presupuesto" in normalize_text(title) else 1)
    found = next(((title, header) for title in candidates if (header := _find_header(sheets[title]))), None)
    if found is None:
        return None

    sheet_name, (header_index, columns) = found
    reading = _read_sheet(sheets[sheet_name], header_index, columns)

    def source(row_number: int, sheet: str = sheet_name) -> str:
        return f"{file_label} · hoja {sheet} · fila {row_number}"

    declared_direct_cost = None
    footer_lines: list[tuple[str, list[object]]] = []
    for row_number, cells in reading.footer:
        label, value = _label_and_value(cells)
        if "costo directo" in normalize_text(label) and value is not None and declared_direct_cost is None:
            declared_direct_cost = value
        footer_lines.append((source(row_number), cells))

    parameter_lines = []
    for title, rows in sheets.items():
        if title != sheet_name and "parametr" in normalize_text(title):
            parameter_lines.extend((source(number, title), list(row)) for number, row in enumerate(rows, start=1))
    parameters = _read_parameters([*parameter_lines, *footer_lines])
    if parameters.currency is None and any("uf" in normalize_text(cell) for cell in sheets[sheet_name][header_index]):
        parameters.currency = "UF"

    rows = [
        BudgetSourceRow(
            code=row.code,
            description=row.description,
            unit=row.unit,
            quantity=row.quantity,
            unit_price=row.unit_price,
            total=row.total,
            source=source(row.number),
        )
        for row in reading.rows
    ]
    return assemble_budget(rows, declared_direct_cost, parameters, sheet_name)
